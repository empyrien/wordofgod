"""Collate printed headings independently by their colour.
python3 -B red.py RAW OOL17_PDF OUT
"""
from spirit import clean,inventory,grams,separated,PdfReader,write,FORM,KNOWN
from spirit import sys,Path,hashlib,Counter,defaultdict
from difflib import SequenceMatcher
from itertools import groupby


def colour_rows(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==KNOWN[0]
    for i,p in enumerate(PdfReader(path).pages[1:],2):
        state={'ink':'other'}
        runs=[]
        def mark(op,args,*rest):
            if op==b'rg':
                state['ink']=({(0,0,1):'blue',(1,0,0):'red',(0,0,0):'black'}.
                              get(tuple(args),'other'))
            elif op==b'g':state['ink']='black' if args==[0] else 'other'
        def text(s,cm,tm,font,size):
            x=clean(s)
            if x:
                runs.append((state['ink'],round(tm[5],1),x))
        p.extract_text(visitor_operand_before=mark,visitor_text=text)
        for (colour,y),it in groupby(runs,key=lambda r:r[:2]):
            yield i,y,colour,''.join(x[-1] for x in it)


def parts(path):
    books=[]
    for i,y,c,s in colour_rows(path):
        if c=='red':
            books.append(dict(index=len(books)+1,pdf=i,level=y,heading=s,body=''))
        elif c=='black':
            books[-1]['body']+=s
            books[-1]['end']=i
        else:assert c=='blue',(i,c,s)
    return books

def all_grams(corpus,n,trim=0):
    idx=defaultdict(list)
    for i,s in enumerate(corpus,1):
        for j in range(trim,len(s)-trim+1-n):
            idx[s[j:j+n]].append((i,j))
    return idx


def shared(s,idx,n):
    pairs=defaultdict(list)
    for j in range(len(s)-n+1):
        for i,k in idx.get(s[j:j+n],()):
            pairs[i].append((j,k))
    return pairs


def measure(s,t,pairs):
    a=set(j for j,k in pairs)
    b=set(k for j,k in pairs)
    m=len(a) if len(s)<=len(t) else len(b)
    n=min(separated(a),separated(b))
    k=min(len(s),len(t))-16
    match=m>=.30*k and n>=4
    return dict(on_i=len(a),on_j=len(b),short17=m,base17=k,separate=n,
        strong=int(match))


def bests(xs,ys,self_test=False):
    # Return all strong pairs and both sides' best short matches, with ties.
    nine=all_grams(ys,9)
    longer=all_grams(ys,17)
    best_l=Counter()
    best_r=Counter()
    a=[]
    for i,s in enumerate(xs,1):
        left=Counter()
        right=defaultdict(set)
        for g,copies in Counter(s[j:j+9] for j in range(len(s)-8)).items():
            found=nine.get(g,())
            for k,l in found:right[k].add(l)
            for k in {k for k,l in found}:left[k]+=copies
        counts={k:v+len(right[k]) for k,v in left.items()}
        hits=shared(s,longer,17)
        for k,c in sorted(counts.items()):
            if self_test and i==k:continue
            t=ys[k-1]
            # Resembles the fraction of possible matches on both sides.
            v=c/(len(s)+len(t)-16)
            a.append((i,k,v,measure(s,t,hits.get(k,()))))
            best_l[i]=max(best_l[i],v)
            best_r[k]=max(best_r[k],v)
    for i,k,v,terms in a:
        if self_test and i>k:continue
        if terms['strong'] or v==best_l[i] or v==best_r[k]:
            s=xs[i-1];t=ys[k-1]
            blocks=SequenceMatcher(None,s,t,autojunk=False).get_matching_blocks()
            match=sum(c for _,_,c in blocks)
            yield dict(i=i,j=k,len_i=len(s),len_j=len(t),**terms,
              best_i=int(v==best_l[i]),best_j=int(v==best_r[k]),
              nine=round(v,6),aligned=match,ratio=round(2*match/(len(s)+len(t)),6),
              longest=max(c for _,_,c in blocks))


# Names for the runs, in inventory order, with ends included.
RUNS={'A':(46,47,93),'B':(48,52,129),'C':(53,68,95),'D':(69,98,134),
      'E':(99,116,111),'F':(117,146,164),'G':(147,238,1),'H':(239,309,194)}


def collate(pi,red):
    inv=[s for p,q,s in pi]
    print_text=[r['body']for r in red]
    loc=[{k:v for k,v in row.items() if k!='body'}|dict(letters=len(row['body']))
         for row in red]
    both=list(bests(inv,print_text))
    wanted={(i,start+i-x):letter for letter,(x,y,start) in RUNS.items() for i in range(x,y+1)}
    assert {i for i,j in wanted}==set(range(46,310))
    assert {j for i,j in wanted}==set(range(1,265))
    selected=[]
    for t in both:
        i=t['i'];j=t['j']
        t.update(p=pi[i-1][0],q=pi[i-1][1],pdf=red[j-1]['pdf'],group=wanted.get((i,j),''))
        if t['group']:
            assert t['best_i'] and t['best_j']
            selected.append(t)
        else:assert not t['strong']
    assert len(selected)==264
    assert [(v['i'],v['j']) for v in selected if not v['strong']]==[(134,181),(146,193)]
    totals=[]
    for group,(x,y,start) in RUNS.items():
        end=start+y-x
        block=[t for t in selected if t['group']==group]
        totals.append(dict(group=group,pi=x,end_pi=y,paragraph=pi[x-1][0],
            to_p=pi[y-1][1],red=start,end_red=end,pdf=red[start-1]['pdf'],
            to_pdf=red[end-1]['end'],units=y-x+1,strong=sum(t['strong'] for t in block),
            letters_pi=sum(t['len_i']for t in block),letters_red=sum(t['len_j']for t in block),
            minimum=min(t['ratio']for t in block)))
    return dict(index=loc,all=both,matched=selected,blocks=totals,
                within_pi=list(bests(inv,inv,True)),within_red=list(bests(print_text,print_text,True)))


def run(raw,older,out):
    pi=inventory(raw)
    red=parts(older)
    assert len(red)==460 and all(r['body'] for r in red)
    for key,v in collate(pi,red).items():
        write(out/('red-'+key+'.csv'),v)
        print(key,len(v))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
