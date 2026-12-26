"""Combine electronic coordinates and separate image observations without filling gaps.
python3 -B persian.py HIDDEN SINGLE
"""
from collections import Counter
from itertools import product
from concordance import comparison, pairs
from pathlib import Path
import sys

from gather_sites import HERE, read, write
from titles import label, LINKS

PROMPTS = {'L8': ('P19','P20'), 'L1': ('P36','P37'), 'L3': ('P47','P48')}
EXPECTED = ['P'+str(i) for i in range(1,83)]
PAIRS = {
    'INBA30': ('current', 'plural', '14', '14'),
    'INBA36': ('short', 'plural', '387', '387'),
    'Princeton23': ('short', 'plural', '35L', '37L'),
    'Columbia': ('current', 'plural', '45', '45'),
    'INBA65': ('current', 'plural', '131', '132'),
}


def collect(hidden,single):
    # Bound the 36 run by the imaged section. Keep both low-margin identifications
    # with a flag. They are NOT additions to the secure machine count.
    seq={'Standard':[(label(i),str(i+1),'segment') for i in range(1,86)]}
    rows=read(hidden/'locations.csv')
    for v in [30,36]:
        data=[]
        for r in sorted((x for x in rows if x['source']==str(v) and x['language']=='P'
                         and x['rank']=='1'), key=lambda x:int(x['word'])):
            page=int(r['page'])
            if v==36 and not 383<=page<=394:continue
            if v==30 and not int(r['secure']):continue
            place=page//2+4 if v==30 else page+1
            data.append((label(int(r['item'])),str(place),'typed' if int(r['secure']) else 'weak+image'))
        seq['INBA'+str(v)]=data
    seq['INBA65']=[(r['id'],str(int(r['page'])+2),'typed/one-half')
                    for r in read(single/'p65.csv') if int(r['secure'])]
    for r in read(HERE/'persian-starts.csv'):
        if r['status']=='cancelled-interior':continue
        frame=r['frame']+dict(right='R',left='L',full='')[r['side']]
        seq.setdefault(r['witness'],[]).append((r['unit'],frame,'image/'+r['status']))
    return seq


def compare(hidden,seq):
    # Compare bodies only. First occurrences, then last, then exclude every
    # ambiguous body in BOTH orders. Also enumerate all independent choices.
    bodies={w:[s for s,_,_ in rows if s.startswith('P')] for w,rows in seq.items()}
    repeats={x for a in bodies.values() for x,n in Counter(a).items() if n>1}
    assert all(Counter(a)[x]<=2 for a in bodies.values() for x in repeats)
    results=[]
    for mode in ['first','last','unique']:
        def fold(a):
            if mode=='first':return list(dict.fromkeys(a))
            if mode=='last':return list(dict.fromkeys(a[::-1]))[::-1]
            return [x for x in a if x not in repeats]
        orders={w:fold(a) for w,a in bodies.items()}
        comp,_=comparison(orders)
        results.extend(dict(mode=mode,**row) for row in comp)
    write(hidden/'persian-pairs.csv',' '.join(results[0]),results)
    results=[]
    a=bodies['INBA36']
    c=bodies['Columbia']
    assert not set(a)-set(c)
    for take in product([1,2],repeat=len(repeats)):
        which=dict(zip(sorted(repeats),take))
        seen=Counter()
        sample=[]
        for s in c:
            seen[s]+=1
            if seen[s]==which.get(s,1):sample.append(s)
        compared,_=comparison(dict(INBA36=a,Columbia=sample))
        results.append(dict(**which,**compared[0]))
    write(hidden/'persian-repeats.csv',' '.join(results[0]),results)
    # Report actual immediate adjacency separately. No deletions, not even
    # of repeated bodies. The headings are ignored on all sides.
    before=pairs(a)
    after=pairs(c)
    modern=pairs(EXPECTED)
    rows=[dict(first=x,second=y,also_in_columbia=int((x,y) in after),
               also_in_standard=int((x,y) in modern)) for x,y in zip(a,a[1:])]
    assert len(rows)==len(before)
    write(hidden/'persian-links.csv',' '.join(rows[0]),rows)


def main(hidden,single):
    obs,heads,summary,tests=[],[],[],[]
    seq=collect(hidden,single)
    compare(hidden,seq)
    for name,rows in seq.items():
        units=[r[0] for r in rows]
        bodies=[s for s in units if s.startswith('P')]
        c=Counter(bodies)
        assert not (set(c)-set(EXPECTED))
        summary.append(dict(witness=name,starts=len(bodies),distinct=len(c),headings=len(set(units)&set(PROMPTS)),
                            repeated=' '.join(s for s in EXPECTED if c[s]>1),
                            unplaced=' '.join(s for s in EXPECTED if not c[s]),order=' '.join(units)))
        for k,(item,place,method) in enumerate(rows):
            obs.append(dict(witness=name,position=k+1,item=item,frame_or_paragraph=place,source=method))
            if item in PROMPTS:
                previous,target=PROMPTS[item]
                left=units[k-1] if k else ''
                right=units[k+1] if k+1<len(units) else ''
                heads.append(dict(witness=name,heading=item,frame_or_paragraph=place,
                                  before=left,after=right,backward=int(left==previous),
                                  forward=int(right==target)))
        if name in PAIRS:
            addr,num,a,b=PAIRS[name]
            assert c['P24']==c['P25']==1
            expected='plural' if addr=='current' else 'singular'
            tests.append(dict(witness=name,frame24=a,address=addr,frame25=b,expected=expected,actual=num,
                              adjacent=int(units.index('P25')==units.index('P24')+1),match=int(num==expected)))
    assert set(PROMPTS)=={'L'+str(i) for i in LINKS.values()}
    for stem,data in [('persian',obs),('persian-order',summary),('headings',heads),('addresses',tests)]:
        write(hidden/(stem+'.csv'),' '.join(data[0]),data)
    for r in summary:print(r['witness'],r['starts'],r['distinct'],r['headings'],r['repeated'],r['unplaced'])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
