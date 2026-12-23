"""Independent supervisor checks. Synthetic texts only. Run from the fifth study."""
from pathlib import Path
import sys,math,random
from fractions import Fraction
from itertools import combinations,product
from collections import Counter,defaultdict
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import fifth_runs as R
import fifth_stats as S
import fifth_tests as T
import check_run as full


def numbers():
    # The same random bits as the sequenced program. Use explicit flips, not lookup tables.
    total=fall=0
    for n in (1,4,8,12,13,14,25,32,51,52,53,104,201):
        for count in (73,5012):
            rng=random.Random(9000+n)
            d=[rng.randrange(-400,450) for _ in range(n)]
            observed=sum(d)
            stream=S.Draw("verify",n,count)
            hits=0
            size=4 if count<=5000 else 13
            for _ in range(count):
                words=[]
                for offset in range(0,n,52):
                    bits=int(stream.random()*2**52)
                    for j,v in enumerate(d[offset:offset+52]):
                        words.append(-v if bits>>j & 1 else v)
                # A flip changes the sign, hence twice the reported tolerance.
                hits+=sum(words)>=observed-2*S.TIE*n
            assert S.swap_test(d,count,S.Draw("verify",n,count))==(hits+1,count+1)
            total+=count
    print("Signed draws",total)
    # Direct enumeration of all binary labels, irrespective of their individual likelihoods.
    counts=0
    for m in range(1,8):
        for n in range(1,8):
            tab=defaultdict(Counter)
            for row in product((0,1),repeat=m+n):
                tab[sum(row)][sum(row[:m])]+=1
            for a in range(m+1):
                for b in range(n+1):
                    dist=tab[a+b]
                    q=Fraction(sum(v for k,v in dist.items() if k>=a),sum(dist.values()))
                    assert S.fisher(a,m,b,n)==math.ceil(q*S.ONE)
                    counts+=1
    print("One-sided exact tables",counts)
    # Independent reduced least squares, each paired work a stratum and each author's other singles a stratum.
    rng=random.Random(721)
    for n in range(1,161):
        rows=[]
        group=defaultdict(list)
        for k in range(n):
            a=rng.choice("bp")
            e,c=rng.choice(((True,False),(False,True),(True,True)))
            x,y=rng.randrange(-800,801) if e else None,rng.randrange(-800,801) if c else None
            rows.append((a,x,y))
            label=k if e and c else a
            if e:
                group[label].append((1,x))
            if c:
                group[label].append((0,y))
        num=den=0
        for pairs in group.values():
            avg=Fraction(sum(x for x,y in pairs),len(pairs))
            num+=sum((x-avg)*y for x,y in pairs)
            den+=sum((x-avg)**2 for x,y in pairs)
        exact=math.floor(num/den) if den else None
        assert S.contrast(rows)==exact
    print("Stratified contrasts",n)
    # Explicit positional comparisons with repeated words, near and far.
    for _ in range(1000):
        dots=[sorted(rng.sample(range(280),rng.randint(1,9)))for _ in range(rng.randint(2,7))]
        for near in (False,True):
            pairs=[]
            for x,y in combinations(dots,2):
                agree=[int(i<j) for i,j in product(x,y) if (abs(i-j)<T.APART)==near]
                if agree:
                    pairs.append((sum(agree),len(agree)))
            assert T.pair_shares(dots,near)==pairs
    print("Pair counts",2000)


def eviction():
    def digests(path):
        trial,_=full.full_trial(full.Trial(path,full.I.library()))
        return trial.digests()
    keep=dict(R.KEEP)
    try:
        with TemporaryDirectory() as d1,TemporaryDirectory() as d2:
            expected=digests(d1)
            R.KEEP.update({k:1 for k in R.KEEP})
            actual=digests(d2)
            assert actual==expected
            print("Same files with forced eviction",len(expected))
    finally:
        R.KEEP.update(keep)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run with checks enabled")
    numbers()
    eviction()
