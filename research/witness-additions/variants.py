"""What in the letter inventory explains a retrieval effect? Post hoc controls.

python3 -B variants.py PRIVATE_SCAN WEIGHT_RESULTS OUTPUT
"""
from collections import Counter,defaultdict
import csv
import gzip
from pathlib import Path
import random
import sys

import numpy as np

from copyweights import CHARS,VALUES,count,near
from gather_sites import read,write


def load_windows(prep,folder):
    rows = defaultdict(list)
    with gzip.open(folder/'positions.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            rows[r['pin']].append(r)
    vtext={}
    for row in (prep/'witnesses.tsv').open():
        v,_,txt = row.rstrip('\n').split('\t')
        vtext[v]=txt.replace(' ','')
    for row in (prep/'records.tsv').open():
        h,f,txt=row.rstrip('\n').split('\t')
        if h not in rows: continue
        w=txt.split()
        units=[]
        for r in rows[h]:
            assert r['family']==f
            i,j = int(r['inventory_word']),int(r['companion_letter'])
            x=''.join(w[i:i+19])
            seq=vtext[r['volume']]
            n=int(r['letters_b'])
            y=seq[j:j+n]
            assert seq[j-18:j]==''.join(w[i-10:i])[-18:] and seq[j+n:j+n+18]==''.join(w[i+19:i+29])[:18]
            assert len(x)==int(r['letters_a']) and (x==y)==(r['edits']=='0')
            units.append((x,y))
        yield h,f,r['volume'],units


def matrices(info):
    # Each column shuffles the original multiset. One condition always binds
    # ha and ta marbuta to a pair with equal value. The numerical value of that
    # pair can be any of the tied values, selected with equal probability.
    changes = sorted(range(len(CHARS)),key=lambda i:(-int(info[i]['change']),i))
    a,b=map(CHARS.index,'هة')
    tied=[k for k,n in Counter(VALUES).items() if n==2]
    rows=[VALUES,[int(r['learned']) for r in info]]
    for test in range(5):
        rng=random.Random(160013+test)
        for _ in range(999):
            if test==0:
                w=rng.sample(VALUES,len(VALUES))
            elif test==1:
                z=rng.choice(tied)
                other=[v for v in VALUES if v!=z]
                rng.shuffle(other)
                w=[z if i in (a,b) else other.pop() for i in range(len(VALUES))]
            else:
                fixed=({a,b},set(changes[:3]),set(changes[:6]))[test-2]
                others = [v for i,v in enumerate(VALUES) if i not in fixed]
                rng.shuffle(others)
                w=[v if i in fixed else others.pop() for i,v in enumerate(VALUES)]
            assert sorted(w)==sorted(VALUES)
            rows.append(w)
    return np.asarray(rows,dtype=np.int32).T.copy()


def run(scan,folder,out):
    out.mkdir(exist_ok=True,parents=True)
    raw=read(folder/'calibration.csv')
    assert [r['letter'] for r in raw]==CHARS
    tables=matrices(raw)
    assigned={r['pin']:r for r in read(folder/'scores.csv')}
    entries=[]
    variation=[]
    for h,f,v,units in load_windows(scan/'prep',folder):
        different=[i for i,(a,b) in enumerate(units) if a!=b]
        if not different: continue
        r=assigned[h]
        x,y=[np.array([count(row[i]) for row in units],dtype=np.int32) for i in (0,1)]
        av,bv=x@tables,y@tables
        record=np.zeros(tables.shape[1])
        kinds=Counter()
        by_kind=defaultdict(list)
        for i in different:
            delta=(x[i]-y[i])
            changed=''.join(c for c,z in zip(CHARS,delta) if z!=0)
            kind='other'
            if not changed:
                kind='same_counts'
            elif changed=='هة' and delta.sum()==0:
                kind='ha_ta_only'
            elif set(changed)<=set('اهيةلو'):
                kind='other_top_six_only'
            s=near(abs(av[i]-bv),i)
            record+=s
            kinds[kind]+=1
            by_kind[kind].append(s)
            if abs(delta).sum() in (1,2):
                variation.append((h[:2],changed))
        record/=len(different)
        assert abs(float(r['abjad'])-record[0])<1e-7
        assert abs(float(r['learned'])-record[1])<1e-7
        entries.append((h,f,v,kinds,record,{k:np.mean(z,axis=0) for k,z in by_kind.items()}))
    assert len(entries)==len(assigned)
    output=[]
    for panel in ['BH+BB','BH','BB','AB']:
        selected=[r for r in entries if r[0][:2] in panel.split('+')]
        for bucket in ('all','same_counts','ha_ta_only','other_top_six_only','other'):
            group=defaultdict(list)
            n=0
            for h,f,v,kinds,record,by_kind in selected:
                if bucket=='all':
                    group[f].append(record)
                    n+=sum(kinds.values())
                elif bucket in by_kind:
                    group[f].append(by_kind[bucket])
                    n+=kinds[bucket]
            if not group:
                continue
            means=np.mean([np.mean(vs,axis=0) for vs in group.values()],axis=0)
            vals=[float(means[0]),float(means[1])] + [float(z.mean()) for z in np.split(means[2:],5)]
            keys='abjad learned random equal_pair fixed_pair fixed_three fixed_six'.split()
            output.append(dict(panel=panel,bucket=bucket,intervals=n,families=len(group),
                               **{k:round(v,8) for k,v in zip(keys,vals)}))
    write(out/'decomposition.csv','panel bucket intervals families abjad learned random equal_pair fixed_pair fixed_three fixed_six',output)
    cases=Counter(s for h,s in variation if h in ('BB','BH'))
    write(out/'small-changes.csv','letters n',[dict(letters=s,n=z) for s,z in cases.most_common()])


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
