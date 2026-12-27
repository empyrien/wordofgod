"""Open the inventory endings only after the opening matches have been registered.
python3 -B heading_read.py RAW OUT
"""
from heading import read,write,sys,letters,Path,exact,signs,opening
from collections import defaultdict,Counter


def texts(raw,rows):
    names={r['pin']for r in rows}
    words=defaultdict(list)
    for line in (raw/'forms.tsv').open():
        if line[:7]in names:
            h,_,*xs=line.split()
            words[h].extend(v for w in xs if (v:=letters(w)))
    assert set(words)==names
    return words


def trimmed(words,r):
    w=words[r['pin']]
    a=int(r['at']);j=0
    while a>=len(w[j]):
        a-=len(w[j]);j+=1
    z=[w[j][a:],*w[j+1:]]
    assert opening(''.join(z))==r['opening']
    return z


def scan(words,r):
    w=trimmed(words,r)
    n,late,anywhere,first=signs(' '.join(w))
    last=signs(' '.join(w[-15:]))[2]
    assert n==len(w)
    b=sum(n>=k for k in (100,300,1000))
    return {**r,'header':int(r['header']),'n':n,'bin':b,'last120':late,
            'last15':last,'anywhere':anywhere,'explicit':first}


def summary(rows,arm):
    group=defaultdict(list);same=defaultdict(list)
    for r in rows:
        group[r['opening'],r['bin']].append(r)
        same[r['volume'],r['opening'],r['bin']].append(r)
    obs,mov,p=exact(group);obs2,mov2,pv=exact(same)
    assert obs==obs2
    n=sum(r['header']for r in rows)
    for mode in ['both','huwa','bism']:
        for k in [1,0]:
            z=[r for r in rows if r['header']==k and mode in ('both',r['opening'])]
            yield dict(arm=arm,opening=mode,header=k,n=len(z),volumes=len({r['volume']for r in z}),
                conflicts=sum(int(r['conflict'])for r in z),
                **{f:sum(r[f]for r in z) for f in ('last120','last15','anywhere','explicit')},
                movable=mov,exact=p,volume_movable=mov2,volume_exact=pv,
                passed=int(n>=10 and mov>=5 and obs*2>n and p<=.01))


def run(raw,out):
    lock=read(out/'heading-lock.csv')
    words=texts(raw,lock)
    ans=[scan(words,r) for r in lock]
    total=[]
    for arm in ['main','earliest']:
        rows=[r for r in ans if r['arm']==arm]
        assert len(rows)==len({r['family']for r in rows})
        total.extend(summary(rows,arm))
    write(out/'heading-read.csv',ans)
    write(out/'heading-results.csv',total)
    for r in total:
        if r['opening']=='both':print(r)
    for k in [1,0]:
        print('first',k,sorted((int(r['volume']),int(r['page']),r['pin'])for r in ans
            if r['arm']=='main' and r['header'] and r['last120']==k)[:4])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
