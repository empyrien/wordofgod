"""Seek ordered triples in the rest of the inventory and typed companions.
python3 -B sequences.py RAW PREP OUTPUT [optional private context file]
A hit gives a window, not an interpretation.
"""
from collections import Counter,defaultdict
from pathlib import Path
import sys
from paris import transcribed,fold,read,MASTER,write
from springs import corpora

SPECS=('plain','trim')
MODES=('same','alternate','nearest')


def names():
    paris,dub=transcribed()
    ref={int(z['row']):fold(z['closing_3']) for z in read(MASTER)}
    return {'Paris':paris,'summary':ref},dub


def lookup(seq,prefix):
    words=defaultdict(set)
    for n,t in seq.items():
        for a in ('','و','ال','وال') if prefix else ('',):
            words[a+t].add(n)
    return {k:tuple(sorted(v)) for k,v in words.items()}


def located(w,index,trim):
    slots={}
    c=0
    for j,t in enumerate(w):
        if trim and t=='و':continue
        a=index.get(t)
        if a:slots[c]=(j,a)
        c+=1
    return slots


def multiples(slots,kind):
    # j is a position in the original record. k is within the search stream.
    # Preserve all possible matches when a spelling occurs twice in the list.
    d=dict(enumerate(slots.values())) if kind=='nearest' else slots
    step=2 if kind=='alternate' else 1
    for k,(j,labels) in d.items():
        if k+2*step not in d or k+step not in d:continue
        for direction in (1,-1):
            for i in labels:
                if (k-step in d and i-direction in d[k-step][1]):continue
                if (i+direction not in d[k+step][1] or
                    i+2*direction not in d[k+2*step][1]):continue
                run=[]
                while k+len(run)*step in d:
                    p,options=d[k+len(run)*step]
                    n=i+len(run)*direction
                    if n not in options:break
                    run.append((p,n))
                yield direction,run


def fixture():
    ind=lookup({1:'من',2:'حق',3:'باب',4:'باب',5:'حق'},True)
    w='ومن و هذا والحق ثم الباب و من و حق و باب باب حق'.split()
    d=located(w,ind,True)
    hits=list(multiples(d,'same'))
    assert (1,[(7,1),(9,2),(11,3),(12,4),(13,5)]) in hits
    assert (1,[(0,1),(3,2),(5,3)]) in multiples(d,'alternate')
    assert (1,[(0,1),(3,2),(5,3)]) in multiples(d,'nearest')
    assert list(multiples(located(w[:6],ind,False),'nearest'))
    assert (-1,[(0,3),(1,2),(2,1)]) in multiples(located(['باب','حق','من'],ind,False),'same')


def main(raw,prep,out,private=None):
    fixture()
    tables,unc=names()
    indices={(s,t):lookup(a,t=='trim') for s,a in tables.items() for t in SPECS}
    rs=[]
    summary=Counter()
    f=private.open('w') if private else None
    for src,h,w,loc in corpora(raw,prep):
        pop=h[:2] if src=='inventory' else 'companions'
        for (table,t),index in indices.items():
            boxes=located(w,index,t=='trim')
            for k in MODES:
                for direction,run in multiples(boxes,k):
                    spots,nums=zip(*run)
                    u=len({tables[table][j] for j in nums})
                    confident=int(table!='Paris' or not unc.intersection(nums))
                    if u<3:continue
                    a,b=spots[0],spots[-1]
                    p,j=loc[a] if loc else ('','')
                    q,l=loc[b] if loc else ('','')
                    rs.append(dict(n=len(rs)+1,source=src,id=h,table=table,form=t,kind=k,
                                   direction=direction,first=nums[0],last=nums[-1],size=len(nums),
                                   distinct=u,certain=confident,p=p,i=j,q=q,j=l,
                                   positions=' '.join(str(z+1) for z in spots)))
                    if f:
                        print(len(rs),h,table,t,k,direction,nums[0],nums[-1],len(nums),
                              ' '.join(w[max(0,a-2):a+5]),'...',' '.join(w[b-1:b+3]),file=f)
                    summary[pop,h if h in ('BB00003','BB00016') else '-',table,t,k,direction]+=1
    if f:f.close()
    out.mkdir(exist_ok=True,parents=True)
    write(out/'sequences.csv',' '.join(rs[0]),rs)
    print('runs',len(rs),'records',len({r['id'] for r in rs}))
    for (p,h,t,v,k,z),m in sorted(summary.items()):
        if v=='trim':print(p,h,t,k,z,m)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
