"""Exact tails for the archived letter-pair test. Includes a post hoc dependency check."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import permutations,groupby
from letters_pairs import info,candidates,score,save,Path,sys

def distribution(row):
    pid,p,lab,scan,expected=row
    counts=Counter(score(s,scan,expected) for s in permutations(lab))
    return score(lab,scan,expected),counts

def joint(cases):
    actual=0;total=Counter({0:1})
    for row in cases:
        n,x=distribution(row);actual+=n
        fresh=Counter()
        for a,b in total.items():
            for i,j in x.items():fresh[a+i]+=j*b
        total=fresh
    prob=Fraction(sum(c for k,c in total.items() if k>=actual),sum(total.values()))
    return actual,prob

def main(out):
    ps,q=info()
    seq=list(candidates(ps,q))
    checks=[];same=[];groups=defaultdict(list)
    for z in seq:
        i,p,labels,scan,gold=z
        got,hist=distribution(z)
        checks.append(dict(passage=i,work=p,word=''.join(labels),size=len(labels),hits=got,
           counts=' '.join(str(hist[j])for j in range(len(labels)+1)),permutations=sum(hist.values())))
        if ''.join(labels)=='عبد':same.append(z)
        groups[p].append(z)
    save(out/'pair-exact.csv',checks)
    single=[min(x,key=lambda z:(-len(z[2]),z[0]))for k,x in sorted(groups.items())]
    rows=[]
    for label,sub in [('all',seq),('one_per_work',single),('abd',same),
                      ('without_abd',[z for z in seq if z not in same]),
                      ('one_per_work_without_abd',[z for z in single if z not in same])]:
        obs,prob=joint(sub)
        rows.append(dict(set=label,passages=len(sub),pairs=sum(len(z[2])for z in sub),
                         hits=obs,exact=str(prob),tail=round(float(prob),10)))
    print(rows)
    save(out/'pair-probability.csv',rows)
if __name__=='__main__':main(Path(sys.argv[1]))
