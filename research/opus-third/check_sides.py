"""Cross-check anonymization, identities, source locations, factorization and exclusion sets."""
from collections import Counter,defaultdict
from pathlib import Path
from itertools import chain
import json, sys
import both_sides as b
import pair_read as pr
import packet as p
import study as s
from read_order import sample
from order_check import load,encoded,put


def audit(collection,root):
    source=root/'both1'
    items=pr.sample(source)
    summary=load(source/'summary.json')
    keys,data,_=sample(root)
    earlier=load(source/'early.json')
    selected=load(source/'calibration.json')
    assert len(selected)==16 and len(items)==22
    held={r['family'] for x in earlier for r in x['sources']}
    held|={f for k in keys.values() for f in k['families']}
    assert sorted(held)==summary['removed']
    banned=set()
    for versions in data.values():
        for a in versions.values():
            banned.update(b.windows([p.show(r[2]) for r in a],7))
    for a in earlier:
        for x in a['sources']:
            banned.update(b.windows([r[2] for part in x['parts'] for r in part],7))
    assert len(banned)==summary['earlier_grams']
    # Every displayed token can be located independently of the compact tape.
    positions=defaultdict(dict)
    needed=set()
    for case in items.values():
        shown=case['shown']
        middle=shown['middle'][0]
        assert middle==shown['middle'][1]
        needed.add(tuple(middle))
        a,d=shown['left']
        x,y=shown['right']
        first=shown['left_middle_check']['first_difference']
        # Check wider than the asserted identity using natural histories with explicit edge markers.
        for n in range(len(middle)+1):
            def count(l,r):
                words=['^']*n+l+middle+r+['$']
                return Counter(tuple(words[j-n:j+1]) for j in range(n,len(words)))
            assert count(a,x)+count(d,y)==count(a,y)+count(d,x)
        assert first>=len(middle)+2
        for i,q in enumerate(case['sources']):
            seq=shown['left'][i]+middle+shown['right'][i]
            if case['kind']=='calibration':
                assert len(seq)==27
                assert not set(b.windows(seq,7)) & banned
                loc=q['positions']
            else:
                loc=[r[:2] for r in chain.from_iterable(q['parts'])]
            assert len(loc)==len(seq)
            for spot,w in zip(loc,seq):
                existing=positions[q['pin']].setdefault(tuple(spot),w)
                assert existing==w
    used=set()
    mids=Counter()
    starts=defaultdict(set)
    for q in selected:
        m=tuple(q['shown']['middle'][0])
        assert m not in mids
        mids[m]=0
        starts[m[0]].add(m)
        for arm in q['sources']:
            assert arm['family'] not in used|held
            used.add(arm['family'])
    import inclusion
    records=0
    docs=Counter()
    needed=set(w for r in items.values() for w in r['measure']['docs'])
    # Check seven-word counts against a fresh stream; skip no within-record boundary case.
    for pin,fam,paras in inclusion.readings(collection):
        if fam in held and pin not in positions:
            continue
        if fam not in held:
            records+=1
        words=set()
        seq=[]
        for n,text in paras:
            i=0
            for word in s.words_of(text):
                if word is not None:
                    i+=1
                if word is None or word.normal==s.END:
                    seq=[]
                    continue
                w=p.show(word.written)
                if pin in positions and (n,i) in positions[pin]:
                    assert w==positions[pin].pop((n,i))
                if fam not in held:
                    if w in needed:
                        words.add(w)
                    seq.append(w)
                    if len(seq)>7:
                        seq.pop(0)
                    if len(seq)==7 and seq[0] in starts:
                        signature=tuple(seq)
                        if signature in starts[seq[0]]:
                            mids[signature]+=1
        docs.update(words)
    assert records==summary['documents']
    assert not any(positions.values())
    assert list(mids.values())==[2]*16
    for item in items.values():
        assert all(docs[w]==n for w,n in item['measure']['docs'].items())
    # Same bytes in the public folder. No titles or source labels in the prompt.
    key=load(root/'pairing'/'key.json')
    for panel in pr.PANELS:
        k,t=pr.panel(panel,items)
        assert t==(root/'pairing'/(panel+'.txt')).read_bytes()
        assert key[panel]['items']==k
        assert len(k)==len(set(v['id'] for v in k.values()))==len(items)
        assert all(v['answer']==('AX' if v['left']==v['right'] else 'AY') for v in k.values())
    print('Verified',records,'training records,',len(mids),'control middles,',len(items),'pairs.')


if __name__=='__main__':
    sys.path.insert(0,str(s.HERE.parent/'all-records'))
    audit(*(Path(x) for x in sys.argv[1:]))
