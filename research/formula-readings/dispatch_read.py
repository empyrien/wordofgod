"""Separate lists, one-recipient notices, language and exactly predicted content.
python3 -B dispatch_read.py RAW OUT
"""
from dispatch import sys,Path,letters,read,write,Counter
from collections import defaultdict
from itertools import groupby
from math import factorial


def site_tests(out):
    s,a,b,x,y=([*read(out/f'dispatch-{n}.csv')]for n in ('sites','a','b','map','pairs'))
    assert len(s)==len(set(r['sha256']for r in s))==251
    s,a,b=({r['code']:r for r in z}for z in [s,a,b])
    assert set(s)==set(a)==set(b)
    print('classes',Counter(r['class']for r in a.values()),Counter(r['class']for r in b.values()))
    print('agreement',sum(a[k]['class']==b[k]['class']for k in s))
    mark=[]
    for k,q in s.items():
        one=sum(r[k]['class']=='ONE'for r in (a,b))
        if one or any(r[k]['language']not in ('','-')for r in (a,b)):
            mark.append(dict(code=k,source=q['source'],page=q['page'],p=q['paragraph'],one=one,
                            class_a=a[k]['class'],class_b=b[k]['class'],a=a[k]['language'],b=b[k]['language']))
    write(out/'dispatch-singles.csv',mark)
    print('singles',Counter(q['one']for q in mark))
    mapped=[r for r in y if int(r['places'])]
    for subset in [mapped,*([r for r in mapped if r[t+'_ab']or r[t+'_ba']]for t in ('any','lead'))]:
        print(len(subset),len({r['code']for r in subset}),len({r['volume']for r in subset}))
    print('windows',len(x),'single or repeated matches',Counter(x['places']for x in mapped))


def clauses(raw,out):
    par=defaultdict(dict)
    for line in (raw/'forms.tsv').open():
        if line[:7]not in ('BH00022','BH00041','BH00013','BH00046'):continue
        h,p,*words=line.split()
        par[h][int(p)]=[letters(t)for t in words if letters(t)]
    results=[]
    def add(k,h,a,b,terms,whole=True):
        for term in terms:
            x=[letters(t)for t in term.split()]
            found=[]
            for i in range(a,b+1):
                row=par[h][i]
                for j in range(len(row)):
                    if whole:ok=row[j:j+len(x)]==x
                    else:ok=(row[j]in {x[0], 'و'+x[0], 'ال'+x[0], 'وال'+x[0]})
                    if ok:found.append(str(i)+'.'+str(j+1))
            results.append(dict(code=k,pin=h,first=a,last=b,term=term,
                              article_or_wa=int(not whole),positions=' '.join(found),n=len(found)))
    for a,b in [(18,20),(21,25)]:
        add('T188','BH00022',a,b,['يا رضا','يا محمد قبل صادق','محمد قبل صادق','محمد صادق'])
    for a,b in [(53,54),(55,56)]:
        add('T148','BH00041',a,b,['امانت','صداقت'],False)
        add('T148','BH00041',a,b,['الامانة و مقامها','الصدق الخالص','بالامانة','الصدق'])
    add('T208','BH00013',79,87,['يا','يا مهدي','يا سليمان'])
    write(out/'dispatch-phrases.csv',results)
    print('found',[(r['code'],r['term'],r['positions'])for r in results if r['n']])


if __name__=='__main__':
    raw,out=map(Path,sys.argv[1:])
    site_tests(out)
    clauses(raw,out)
