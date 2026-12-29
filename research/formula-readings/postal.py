"""Trace the enclosed writings and the dispatch note.
python3 -B postal.py RAW PREP ADDITIONAL_XHTML PAGE_SEEK OUT
Build page_seek.cpp with C++17. Coordinates only. No passages are exported.
"""
from page_words import read,write,sys,Path,docs,letters,defaultdict,bisect_right,accumulate,checks
from heading import anthology
from heading_lock import cost
from itertools import groupby,islice
import random,subprocess


def questions(file):
    (pp,)=tuple(ps for i,ps,ids in anthology(file)if '271106899'in ids)
    assert len(pp)==27
    z=['']+[letters(t)for a,t in pp]
    q={}
    for label,i,j in [('A',7,9),('B',10,11),('C',12,13),('D',14,16)]:
        q[label]=''.join(z[i:j+1])
        q[label+'-body']=''.join(z[i+1:j+1])
    for key in ['D','D-body']:
        assert q[key].endswith('انتهي')
        q[key+'-short']=q[key][:-5]
    # Two supplementary prayer checks, kept separate from the four units.
    q['A-prayer']=z[9];q['D-prayer']=z[16][:-5]
    parent=''.join(z);k=parent.rindex('پوسته')
    q['post']=parent[k-100:k+5+100]
    q['instruction']=z[17]
    assert len(q['post'])==100+len(parent)-k
    return q


def decode(line):
    n,*w=map(int,line.split())
    assert len(w)==5*n and n
    return [tuple(w[k:k+5]) for k in range(0,len(w),5)]


def seek(prog,items,qs):
    # Translate Arabic letters into single bytes, identical mapping on both sides.
    chars=sorted(set(''.join(qs)+''.join(items)))
    assert len(chars)<=93
    tr=str.maketrans(''.join(chars),''.join(chr(i+33)for i in range(len(chars))))
    tail=' '+' '.join([str(len(qs)),*(q.translate(tr)for q in qs)])+'\n'
    task=''.join(t.translate(tr)+tail for t in items)
    ret=subprocess.run([str(prog.resolve()),'--ranges'],input=task,capture_output=True,
                       text=True,check=True)
    lines=ret.stdout.splitlines()
    assert len(lines)==len(items)*len(qs)
    return iter(map(decode,lines))


def check(prog):
    checks(prog)
    rng=random.Random(92311)
    for m in [1,4,5,10,26,62,63,64,65,87,127,128,129,257]:
        q=''.join(rng.choices('abc',k=m))
        variants=[q+'c'+q, q[3:]+'d'+q, q[:-1]+'f'+q[1:]+q,'x'*92,
                  'a'*37+q[:m//2]+'c'+q[m//2:]+'bc'*3+q,'bcabca']
        for t,hits in zip(variants,seek(prog,variants,[q]),strict=True):
            row=[0]*(len(t)+1)
            for i,x in enumerate(q,1):
                r=[i]
                for j,y in enumerate(t,1):
                    r.append(min(row[j-1]+(x!=y),row[j]+1,r[-1]+1))
                row=r
            spans=[]
            for passed,seq in groupby(range(len(row)),key=lambda j:5*row[j]<=m):
                if passed:
                    ix=list(seq)
                    d,b=min((row[j],j)for j in ix)
                    spans.append((ix[0],ix[-1],d,b))
            if not spans:spans=[(0,0,min(row),row.index(min(row)))]
            assert [(l,h,d,b)for l,h,d,a,b in hits]==spans
            assert all(cost(q,t[a:b])==d for l,h,d,a,b in hits)


def inventory(raw):
    def forms():
        for line in (raw/'forms.tsv').open():
            if line.strip():
                h,p,*w=line.split()
                yield h,int(p),letters(''.join(w))
    seen=set()
    for h,g in groupby(forms(),key=lambda v:v[0]):
        assert h not in seen
        seen.add(h)
        yield h,[(p,p,z)for _,p,z in g if z]


def details(kind,h,parts,text,label,q,hit):
    lo,hi,d,a,b=hit
    n=len(q);m=len(text)
    ends=list(accumulate(len(s)for p,k,s in parts))
    start=parts[bisect_right(ends,a)][:2] if b>a else ('','')
    stop=parts[bisect_right(ends,b-1)][:2] if b>a else ('','')
    # The global score uses no free ends. Count a distinct record only if the
    # edit cost is <=20% of BOTH lengths and the interval spans >=80% of it.
    full=cost(q,text)if kind=='PI'and 5*d<=n else ''
    whole=int(full!=''and max(n,m)>=1 and 5*full<=min(m,n)and 5*(b-a)>=4*m)
    return dict(corpus=kind,name=h,label=label,n=n,m=m,low=lo,high=hi,begin=a,end=b,
                edit=d,ratio=round(1-d/n,6),pass80=int(d*5<=n),first=start[0],
                last=stop[0],paragraph=start[1],end_paragraph=stop[1],
                outside=m-b+a,global_edit=full,whole=whole)


def search(prog,kind,parts,qs):
    it=iter(parts)
    failed={};hits=[];seen=0;empty=0
    while block:=list(islice(it,256 if kind=='PI'else 3)):
        data=[(str(h),ps,''.join(z for _,_,z in ps))for h,ps in block if ps]
        empty+=len(block)-len(data);seen+=len(data)
        if not data:continue
        ans=seek(prog,[t for h,ps,t in data],list(qs.values()))
        for h,ps,t in data:
            for label,q in qs.items():
                for res in next(ans):
                    if res[0]:
                        hits.append(details(kind,h,ps,t,label,q,res))
                    elif label not in failed or res[2]<failed[label]['edit']:
                        failed[label]=details(kind,h,ps,t,label,q,res)
    print(kind,seen,empty,len(hits),'passing ranges',flush=True)
    for r in hits+list(failed.values()):
        # Body and short versions count as evidence of a neighbour too.
        z=[x for x in hits if x['name']==r['name'] and x['label'][0]in 'ABCD' and
           x['label'][0]!=r['label'][0] and 'prayer'not in x['label'] and
           max(x['begin']-r['end'],r['begin']-x['end'])<=1500]
        r['others']=''.join(sorted({x['label'][0]for x in z}))
        r['isolated']=int(r['pass80']and r['label'][0]in 'ABCD'and not z)
        if r['pass80']and r['label']in ['A','B','C','D','post']:
            print(kind,r['name'],r['label'],r['ratio'],r['first'],r['last'],r['whole'],r['others'])
    return hits+list(failed.values())


def run(raw,prep,file,prog,out):
    qs=questions(file)
    print({h:len(q)for h,q in qs.items()},flush=True)
    check(prog)
    hits=search(prog,'PI',inventory(raw),qs)
    hits+=search(prog,'INBA',docs(prep),qs)
    write(out/'postal.csv',hits)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
