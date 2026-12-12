"""Compare the numbered litany and rank all literal gate sections for the nine extracts."""
from collections import Counter, defaultdict
from pathlib import Path
import json,re,sys
from matrix import HERE,records,paragraphs,normalize,pairs,scores

def pieces(a):
    g=0
    for i,p in enumerate(a,1):
        if p.startswith('[واحد'):
            g=i
            continue
        if g:yield i,g,normalize(p).split()

def grams(w,n):
    return {tuple(w[j:j+n]) for j in range(len(w)-n+1)}

def rank(a,b,n):
    keys=[grams(t.split(),n) for t in b]
    d={k:defaultdict(list) for k in set().union(*keys)}
    for i,g,w in pieces(a):
        for k in grams(w,n)&d.keys():d[k][g].append(i)
    rows=[]
    for words in keys:
        count=Counter()
        addr=defaultdict(Counter)
        for k in words:
            if len(d[k])!=1:continue
            g,ii=next(iter(d[k].items()))
            count[g]+=1
            addr[g].update(ii)
        best=max(count.values(),default=0)
        top=sorted(g for g in count if count[g]==best)
        rows.append(dict(total=len(words),score=best,second=sorted([*count.values(),0,0])[-2],
            matches=[[g,a[g-1],sorted(addr[g].items())] for g in top]))
    return rows

def has(line,pattern):
    return ' '+normalize(pattern)+' ' in ' '+line+' '

def analyze(f):
    a=paragraphs(next(records(f,'BB00003'))[2])
    b=paragraphs(next(records(f,'BB00373'))[2])
    assert len(b)==9
    q=normalize(b[1]).split()
    t=normalize(a[5360]).split()
    assert len(q)==len(t)==95
    result=scores(q,0,pairs(t,0))
    del result['prefix'],result['both']
    fields=b[1].split()
    result.update(numbers=[int(x) for x in fields[1::6]],after_qul=all(x=='قل' for x in fields[::6]),
        positions=[i+1 for i,y in enumerate(result['names']) if y],
        same=[pairs(q,0)[i-1]==pairs(q,0)[j-1] for i,j in ((4,19),(11,12))])
    b=list(map(normalize,b))
    def simple(s):return s.replace('شييء','شيء').replace('تسعه','تسعة')
    p=simple(b[2])
    short='تسعة عشر دعاء'
    long='كل واحد يكثر في عدد الواحد ثم في كل شيء'
    markers=['بين العالم و العليم تلك التسعه','في احدي عشر سنه كل خير تدركون']
    after=dict(opening=p.startswith('ذلك مفاتيح علم في عدد كل شيء '),short=has(p,short),
        long_after=has(p.partition(short)[-1],long),endings=[[j for j,x in enumerate(b,1) if has(simple(x),simple(y))] for y in markers])
    checks=['يوم الاستقلال','ليضاعفن اموالكم في الحيوة الاولي ثم حسناتكم في الحيوة الاخري','اذا اردت موت احد',
            'ذرية طيبة','جمالا جاملا جميلا','ايام حملها','من صنع الله المهيمن المتعال','الاجمل الاجمل']
    z=list(pieces(a))
    search={s:[[i,g] for i,g,w in z if has(' '.join(w),s)] for s in checks}
    local={j:[has(' '.join(normalize(x) for x in a[j-1:j+2]),s) for s in checks[:3]] for j in (4388,4392,4395)}
    return dict(alignment=result,following=after,gates=len({g for _,g,_ in z}),
        phrases=search,local=local,**{str(n):rank(a,b,n) for n in (3,5)})
if __name__=='__main__':
    d=analyze(Path(sys.argv[1]))
    data=json.dumps(d,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
    p=HERE/'sources.json'
    if '--create' in sys.argv:
        with p.open('x') as out:out.write(data)
    else:assert data==p.read_text()
    print({k:v for k,v in d.items() if k not in ('3','5')})
    for n in ('3','5'):
        for i,r in enumerate(d[n],1):
            print(n,i,r['score'],r['second'],r['matches'][:4])
