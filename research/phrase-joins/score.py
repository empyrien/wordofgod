"""Check complete paired votes, source groupings and exact support sign tests."""
from collections import Counter, defaultdict
from pathlib import Path
import csv, json, math, sys

HERE=Path(__file__).resolve().parent


def votes(path, ids):
    out={}
    for line in path.read_text().splitlines():
        i,v,rest=line.split('|',2)
        i=int(i.strip())
        assert i in ids and i not in out and v in 'YUN' and len(v)==1 and rest.strip()
        out[i]=v
    assert set(out)==set(ids)
    return out


def tally(paths, ids):
    a,b=[votes(p,ids) for p in paths]
    return {i:a[i]+b[i] for i in ids}


def compare(s):
    return dict(left=sum(a and not b for a,b in s),right=sum(b and not a for a,b in s),
                both=sum(a and b for a,b in s),neither=sum(not a and not b for a,b in s),
                win_with_half_ties=sum(.5+.5*(a-b) for a,b in s)/len(s))


def measured():
    sets=defaultdict(lambda:defaultdict(list))
    with (HERE/'sets.tsv').open() as f:
        for r in csv.DictReader(f,delimiter='\t'):
            if r['block'].split('-')[2] not in ['BB','BH']:
                continue
            ok=all(int(r['join'+str(i)+str(i+1)])>=3 for i in range(1,4))
            rest=all(int(r['join'+str(i)+str(i+1)])>=3 for i in (4,5))
            sets[r['block']][r['arm']].append((ok,int(r['supported_orders'])>0,rest))
    splits={}
    for split in ['1','3']:
        blocks=[v for k,v in sets.items() if k.split('-')[0]==split]
        assert all(len(b[k])==6 for b in blocks for k in ('written','exchanged'))
        comps={}
        for name,j in [('fixed',0),('any',1)]:
            diffs=[sum(r[0] for r in b['written'])-sum(r[j] for r in b['exchanged']) for b in blocks]
            w,l=sum(d>0 for d in diffs),sum(d<0 for d in diffs)
            p=min(1,2*sum(math.comb(w+l,i) for i in range(min(w,l)+1))/2**(w+l))
            comps[name]=dict(wins=w,losses=l,ties=len(blocks)-w-l,sign_p=p)
        for k in ('written','exchanged'):
            rows=[x for b in blocks for x in b[k]]
            comps[k]=dict(sets=len(rows),fixed=sum(o for o,a,t in rows),
                          any_order=sum(a for o,a,t in rows),fixed_and_later=sum(o and t for o,a,t in rows))
        splits[split]=comps
    return splits


def grade(src):
    key=json.loads((src/'key.json').read_text())
    decks=defaultdict(list)
    for k,r in key.items():
        assert len(r['members'])==1
        decks[r['deck'].replace('-','')].append(int(k[1:]))
    labels={}
    for deck,ids in decks.items():
        labels.update(tally([HERE/'answers'/(deck+s+'.psv') for s in 'ab'],ids))
    assert len(labels)==128
    openings=defaultdict(dict)
    groups=defaultdict(dict)
    votes_by_id={}
    for k,r in key.items():
        v=labels[int(k[1:])]
        m=r['members'][0]
        arm=m['arm']
        for lang in [r['lang'],'both']:
            openings[lang].setdefault(arm,Counter())[v]+=1
        if arm in ('cento','reorder','scramble'):
            groups[m['parent']][arm]=v=='YY'
        votes_by_id[k]=[r['lang'],arm,v,m['parent']]
    assert len(groups)==32 and all(len(g)==3 for g in groups.values())
    contrasts={other:compare([(g['cento'],g[other]) for g in groups.values()])
               for other in ['reorder','scramble']}
    with (HERE/'extension'/'lookup.csv').open() as f:
        roles={int(r['id']):r['role'] for r in csv.DictReader(f)}
    ends=tally([HERE/'extension'/('d%d.psv'%i) for i in (1,2)],roles)
    return dict(votes=votes_by_id,openings=openings,paired=contrasts,
                extension=Counter(roles[k]+'_'+v for k,v in ends.items()),order_comparison=measured())


if __name__=='__main__':
    d=grade(Path(sys.argv[1]))
    print(d['openings']['both'],d['extension'],d['order_comparison'])
    with Path(sys.argv[2]).open('x') as f:
        json.dump(d,f,indent=2,sort_keys=True)
        f.write('\n')
