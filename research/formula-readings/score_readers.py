"""Score the recorded anonymous judgements. python3 -B score_readers.py RAW OUT
No model calls. The proposed completions are guesses, never quotations.
"""
from clause_reader import choose
from locate_reader import blind
from clause import GAP
from page_words import sys,Path,read,write,letters
from math import comb
from collections import Counter


def split(s):
    return [letters(t)for t in s.split() if letters(t)]


def run(raw,out):
    marked={m['item']:(m,x+y,z)for m,x,z,y in choose(raw)}
    unmarked={m['item']:(m,x,z)for m,x,z in blind(raw)}
    allrows=[]
    for col,panel in [('marked',marked),('open',unmarked)]:
        file=out/('page-'+col+'-answers.csv')
        if not file.exists():continue
        seen=set()
        for a in read(file):
            key=a['item']
            m,x,z=panel[key]
            flags=a['response']=='GAP'
            assert a['response'] in ('GAP','KEEP')
            assert (a['reader'],key)not in seen
            seen.add((a['reader'],key))
            if m['kind']=='parallel':z=split(GAP)
            c=(10 if col=='marked'else m['cut'])if z else ''
            k=''
            if flags:
                if col=='marked':k=10
                else:
                    before,after=split(a['before']),split(a['after'])
                    pos=[i for i in range(2,len(x)-1)if x[i-2:i]==before and x[i:i+2]==after]
                    if len(pos)==1:k=pos[0]
            supplied=split(a['proposal'])
            exact=int(bool(z) and c==k)
            near=int(bool(z)and k!='' and abs(c-k)<=1)
            common=sum((Counter(supplied)&Counter(z)).values())
            allrows.append(dict(panel=col,reader=a['reader'],item=key,kind=m['kind'],
                  flagged=int(flags),location=k,actual=c,exact=exact,within_one=near,
                  words=len(supplied),same_bag=common,first=int(bool(z and supplied) and z[0]==supplied[0]),
                  last=int(bool(z and supplied)and z[-1]==supplied[-1]),
                  full_words=int(exact and supplied==z),
                  full_letters=int(exact and ''.join(supplied)==''.join(z))))
        for name,_ in seen:assert {k for u,k in seen if u==name}==set(panel)
    result=[]
    for design,name,kind in sorted({(r['panel'],r['reader'],r['kind']) for r in allrows}):
        rows=[r for r in allrows if (r['panel'],r['reader'],r['kind'])==(design,name,kind)]
        res=dict(panel=design,reader=name,kind=kind,n=len(rows),
                 **{k:sum(r[k] for r in rows)for k in ['flagged','exact','within_one','first','last','full_words','full_letters']})
        if design=='open'and kind=='removed':
            n=res['n'];k=res['exact']
            res['uniform_tail']=sum(comb(n,i)*26**(n-i)for i in range(k,n+1))/27**n
        result.append(res)
        print(design,name,kind,*(res[k]for k in ('n','flagged','exact','within_one','first','last','full_words')))
    write(out/'page-verdicts.csv',allrows)
    write(out/'page-readers.csv',result)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
