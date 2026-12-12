"""Recompute the alternatives on the previously published table, not a holdout."""
from math import factorial
from counts import HERE, VAL, ABC, ab, json


def base(limit, digit=True):
    groups = []
    for d in range(1,10):
        a = [n for n in range(1,limit+1) if set(str(n)) <= set("0"+str(d))]
        groups.append(sum(sum(map(int,str(n))) for n in a) if digit else len(a))
    return [len(ABC),sum(len(str(VAL[c])) for c in ABC)] + groups


def main():
    ref = json.loads((HERE.parent/'fourteen/table.json').read_text())
    goal = base(ab('المستغيث'))
    assert goal == ref['base']
    matches = [x for x in range(1,2223) if x>=2000 and base(x)==goal]
    assert matches == list(range(2022,2200))
    print('range',min(matches),max(matches),len(matches),'sum',sum(goal))
    for name,values,formula in [
        ('minus eleven',goal,lambda x,r,c:x*r-11*(r==19 and c==11)),
        ('no exception',goal,lambda x,r,c:x*r),
        ('constant',goal,lambda x,r,c:x+r-1),
        ('recursive',goal,lambda x,r,c:x*factorial(r)),
        ('cap',goal,lambda x,r,c:min(x*r,2041)),
        ('limit 2001',base(2001),lambda x,r,c:x*r),
        ('raw count',base(2041,False),lambda x,r,c:x*r)]:
        cells=ref['cells']
        pred=[formula(values[a['column']-1],a['row'],a['column']) for a in cells]
        print(name,'numbers',sum(x==a['number'] for x,a in zip(pred,cells)),
              'names',sum(x==a['name_value'] for x,a in zip(pred,cells)),
              'both',sum(x==a['number']==a['name_value'] for x,a in zip(pred,cells)))


if __name__=='__main__':
    main()
