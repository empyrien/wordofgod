"""Compare all qualifying start and end combinations with a slow reference."""
from pathlib import Path
from collections import Counter
import subprocess,random,sys


def ends(s,t):
    row=[0]*(len(t)+1)
    for i,x in enumerate(s,1):
        a=[i]
        for j,y in enumerate(t,1):
            a.append(min(a[-1]+1,row[j]+1,row[j-1]+int(x!=y)))
        row=a
    return [(i,d)for i,d in enumerate(row)if d<=12]


def ref(a,b,t):
    return {(x,len(t)-y,dx,dy)for x,dx in ends(a,t)
            for y,dy in ends(b[::-1],t[::-1]) if x<=len(t)-y<=x+40}


def test(prog):
    rng=random.Random(41322)
    counts=Counter(); cases=[]
    for i in range(144):
        ab='a'if i<3 else 'ab'if i<18 else 'abcdefghijklmno'
        pick=lambda n:''.join(rng.choices(ab,k=n))
        a,b=pick(60),pick(60)
        def edit(t,k):
            for _ in range(k):
                j=rng.randrange(len(t))
                op=rng.randrange(3)
                t=t[:j]+(pick(1)if op else '')+t[j+(op!=1):]
            return t
        k=i%16
        t=pick(i%7)+edit(a,k)+pick([0,1,4,18,35,40,41,60][(i//4)%8])+edit(b,k)+pick(i%18)
        if i%11==0:t+=pick(71)+a+b
        cases.append((a,b,t))
    for k in (0,1,12,13,40,41):
        a=pick(60);b=pick(60)
        # Leave exactly one unaltered seed in each flank.
        c=''.join('q'if j in {i*60//13 for i in range(12)}else s for j,s in enumerate(a))
        d=''.join('q'if j in {i*60//13 for i in range(12)}else s for j,s in enumerate(b[::-1]))
        cases.append((a,b,c+pick(k)+d[::-1]))
    raw=str(len(cases))+'\n'+''.join(a+' '+b+'\n'for a,b,_ in cases)
    raw+=''.join(str(i)+' '+t+'\n'for i,(_,_,t)in enumerate(cases))
    out=subprocess.run([str(prog.resolve())],input=raw,text=True,check=True,capture_output=True).stdout
    actual=[set()for _ in cases]
    for ln in out.splitlines():
        i,j,*w=map(int,ln.split())
        if i==j:
            assert tuple(w)not in actual[i]
            actual[i].add(tuple(w))
    for i,(a,b,t)in enumerate(cases):
        want=ref(a,b,t)
        assert want==actual[i],(i,len(want),len(actual[i]),list(want^actual[i])[:2])
        counts['pairs']+=len(want);counts['nonempty']+=bool(want)
    print(len(cases),dict(counts))


if __name__=='__main__':test(Path(sys.argv[1]))
