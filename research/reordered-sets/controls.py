"""Calibrate a first-letter circuit after a broad search. No independence assumption."""
from search import (HERE,sys,Path,records,json,Counter,defaultdict,streams,
    discovery,scan,product,math,permutations,argparse)
from fractions import Fraction
from random import Random

def trails(u,edges):
    if not edges:
        yield [u]
        return
    for a,b in edges:
        if a!=u:continue
        for suffix in trails(b,edges-{(a,b)}):
            yield [u]+suffix


def check(s):
    n=len(s)
    ans=set()
    for i in range(n-12):
        for k in range(3,20):
            if k<=4 and i+k*math.factorial(k)<=n:
                rows=[tuple(s[t:t+k]) for t in range(i,i+k*math.factorial(k),k)]
                if 0 not in rows[0] and len(set(rows[0]))==k and set(rows)==set(permutations(rows[0])):
                    ans.add((i,k,0))
            if k<4:continue
            if i+k*k<=n:
                rows=[s[t:t+k] for t in range(i,i+k*k,k)]
                target=set(rows[0])
                if 0 not in target and len(target)==k and all(set(v)==target for v in rows+list(zip(*rows))):
                    ans.add((i,k,1))
            for step in [1,2]:
                for loops in [0,1]:
                    length=k*(k-1+loops)
                    stop=i+step*(length-1)+2
                    if stop>n:continue
                    cells=s[i:stop]
                    letters=set(cells)
                    if len(letters)!=k or 0 in letters:continue
                    expected={(a,b) for a in letters for b in letters if a!=b or loops}
                    if set(zip(cells[::step],cells[1::step]))==expected:
                        ans.add((i,k,step*2+loops))
    return ans


def chance(s):
    # Zero is an empty slot, never a letter. Exclude it from all choices,
    # retain it in the total alphabet from which a window is sampled.
    n=len(s)
    if n<13:return 0.
    counts=Counter(s)
    counts.pop(0,None)
    occ=[c for c in counts.values() if c>=3]
    if len(occ)<4 or max(occ)<4:return 0.
    a=b=c=0
    values=[m*(m-1)*(m-2) for m in occ]
    for v in values:
        c+=b*v
        b+=a*v
        a+=v
    choices=sum(v*(m-3)*(c-v*(b-v*(a-v))) for m,v in zip(occ,values))
    return 768*choices/math.perm(n,13)


def test(exe):
    circuits=list(trails(1,{(x,y) for x in range(1,5) for y in range(1,5) if x!=y}))
    assert len(circuits)==768 and all(t[0]==t[-1]==1 for t in circuits)
    expected=Fraction(768*24*6**3,math.factorial(13))
    assert chance(circuits[0])==float(expected)
    rng=Random(104389)
    tests=[list(range(1,5))*7, list(sum(permutations([1,2,3]),()))]
    for i in range(200):
        k=rng.randint(3,7)
        tests.append([rng.randint(0,k) for _ in range(rng.randint(13,48))])
        base=rng.choice(circuits)
        tests.append([1,3]+base+[0])
        tests.append([1]+rng.sample(base,len(base)))
        tests.append([1+(x+y)%k for x in range(k) for y in range(k)])
    for t,a in zip(tests,scan(exe,tests)):assert check(t)==set(a),(t,check(t),a)
    return dict(trails=len(circuits),probability=str(expected),validated=len(tests))


def run(f,exe):
    out=dict(test=test(exe))
    counts=defaultdict(Counter)
    named=[]
    for k,_,raw in records(f):
        partition='discovery' if discovery(k) else 'reserve'
        for data,s in streams(k,raw):
            _,_,m,side,_,mode,terms=data
            key=partition+'-'+k[:2]+'-'+mode
            d=counts[key]
            d['windows']+=len(s)-12
            d['expected']+=(len(s)-12)*chance(s)
            if mode=='first' and m=='ثم بما' and side=='after':
                named.append(dict(pin=k,part=partition,n=len(s),windows=len(s)-12,
                                  expected=(len(s)-12)*chance(s)))
            for i in range(0,len(s)-12,26):
                v=s[i:i+26]
                d['block_windows']+=len(v)-12
                d['block_expected']+=(len(v)-12)*chance(v)
    out['streams']={k:dict(v) for k,v in sorted(counts.items())}
    out['named']=sorted(named,key=lambda t:t['pin'])
    for part in ('discovery','reserve'):
        hits=json.loads((HERE/(part+'.json')).read_text())['hits']
        print(part,len(hits),'hits, actual four-symbol circuits',
              sum(r['kind']=='chain' and r['size']==4 for r in hits),
              'within blocks',sum(r['kind']=='chain' and r['size']==4 and
                                   (r['start']-1)%26<=13 for r in hits))
        print({x:round(sum(v[x] for k,v in counts.items() if k.startswith(part)),5)
               for x in ('expected','block_expected','windows','block_windows')})
        print('Marker',sum(r['windows'] for r in named if r['part']==part),'starts')
    return out


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('collection',type=Path)
    cli.add_argument('executable',type=Path)
    cli.add_argument('--create',action='store_true')
    a=cli.parse_args()
    res=run(a.collection,a.executable.resolve())
    path=HERE/'controls.json'
    if a.create:
        with path.open('x',encoding='utf8') as fp:fp.write(json.dumps(res,indent=1)+'\n')
    else:assert json.loads(path.read_text())==res
