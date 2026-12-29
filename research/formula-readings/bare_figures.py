"""Restore unfiltered decimal groups in two-sided comparisons. No new matching.
python3 -B bare_figures.py RAW COLLECTION PREP BRL OUT
"""
from heading import letters,read,write,sys,Path,paras,anthology,num,re,Counter,defaultdict
from numbered_names import books,PAGE
from postal import inventory
from unicodedata import normalize
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"partial-inventory"))
from inventory import paragraphs,records


def positions(parts):
    groups=defaultdict(list);offset=0;depth=0;text=[]
    for j,p,raw in parts:
        s=num(raw);last=0
        for m in re.finditer(r'\[|\]|[0-9]+',s):
            txt=letters(s[last:m.start()])
            text.append(txt);offset+=len(txt)
            tok=m[0];last=m.end()
            if tok=='[':depth+=1
            elif tok==']':depth=max(0,depth-1)
            else:
                kind='inside'if depth else 'gloss'if s[last:].lstrip().startswith('[')else 'bare'
                groups[offset].append((tok,kind,j,p))
        txt=letters(s[last:]);text.append(txt);offset+=len(txt)
    return ''.join(text),groups


def typed(sources,prep):
    paths={r['witness']:Path(r['docx'])for r in read(prep/'witness-manifest.tsv','\t')}
    for v,doc,ends,rows in books(prep):
        parts=[];p=0
        for j,line in enumerate(paras(paths[v])):
            s=num(line)
            if m:=PAGE.match(s):
                p=int(m[1]or m[2]);s=s[m.end():]
            parts.append((j,p,s))
        t,g=positions(parts)
        assert t==doc,v
        used=Counter()
        for r in rows:
            a=r['at'];k=r['paragraph'];digits=str(r['value']).zfill(r['digits'])
            opt=[kind for d,kind,j,p in g[a]if j==k and d==digits]
            key=a,k,digits
            sources[r['id']]=opt[used[key]]
            used[key]+=1
        yield v,g


def codes(raw,collection,wanted):
    expected={h:ps for h,ps in inventory(raw)if h in wanted}
    assert wanted==expected.keys()
    for h,_,doc in records(collection):
        if h not in expected:continue
        parts=[(j,j,normalize("NFKC",s))for j,s in enumerate(paragraphs(doc),1)]
        chk=[(j,j,z)for j,p,s in parts if (z:=letters(s))]
        if chk!=expected[h]:
            yield h,None
            continue
        t,g=positions(parts)
        assert t==''.join(z for _,_,z in expected[h])
        yield h,g


def main(raw,collection,prep,brl,out):
    sites={r['id']:r for r in read(out/'numbered-sites.csv')}
    rows=read(out/'numbered-scores.csv')+read(out/'numbered-bab.csv')
    keep=[r for r in rows if r['a']==r['b']]
    wanted={r['target']for r in keep if r['target'].startswith(('BH','BB'))}
    sources={}
    index=dict(typed(sources,prep))
    index.update(codes(raw,collection,wanted))
    for i,lines,_ in anthology(brl):
        h=f'BRL{i:03d}'
        index[h]=positions((j,j,s)for j,(_,s)in enumerate(lines,1))[1]
    output=[]
    for r in keep:
        h=r['target'];k=r['id'];s=sites[k];a=int(r['a'])
        src=str(s['value']).zfill(int(s['digits']))
        v=index[h];hits=v.get(a,[])if v is not None else []
        y=[d for d,kind,j,p in hits if kind=='bare']
        status=('unverified'if v is None else 'excluded source'if sources[k]!='bare'else
                'gloss or inside'if not y and hits else 'unusable BRL absence'if not y and h.startswith('BRL')else
                'no digits'if not y else 'compound'if len(y)>1 else 'same'if y==[src]else
                'padding'if int(y[0])==int(src)else 'different')
        output.append(dict(id=k,page=s['page'],para=s['paragraph'],src=src,kind=sources[k],arm=s['arm'],
            target=h,first=r['first'],at=a,dl=r['dl'],dr=r['dr'],ties=r['ties'],status=status,
            figures='|'.join(y),all_digits='|'.join(f'{d}/{kind}/{p}/{j}'for d,kind,j,p in hits)))
    print(len(rows),len(keep),Counter(r['status']for r in output))
    write(out/'bare-figures.csv',output)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
