"""Check the six advances in the 9,257 sites and compare the Iqan witnesses.

Does not modify the original search or substitute one set of advances for another.
"""
import json,sys
from collections import Counter
from pathlib import Path
from screen import HERE,read,dump,sites,ints,load,replay,h
sys.path.insert(0,str(HERE.parent/'number-readings'))
from whole_editions import library


def check(raw,volumes,out):
    out.mkdir()
    wanted=[30,30,5,1,30,1]
    data=sites()
    votes={(r['route'],r['arm']):r['vote'] for r in read(HERE/'counts/votes.csv')}
    family=[]
    for r in data:
        x=ints(r['steps'])[:12]
        for i in range(7):
            if x[i:i+6]==wanted:
                family.append([r['id'],r['source'],r['source_paragraph'],r['word'],r['target'],
                               r['paragraph'],i+1,votes[r['id'],'order'],votes[r['id'],'rival']])
    assert len(family)==len({r[0] for r in family})==81
    dump(out/'six.csv','route source para word destination start sequence_at original rival',family)
    r=next(r for r in data if r['id']=='88')
    assert (r['source'],r['target'],int(r['paragraph']))==('BB00381','BH00002',29)
    meta,forms=load(raw,[r])
    w=forms['BH00002']
    refs=list(library(volumes))
    t,ids=next((v,anchors) for k,v,anchors in refs if k=='fa1')
    assert len(t)==len(w)==35753 and w==t
    start=int(r['base'])
    addresses,other=replay(r,meta)
    band=[]
    for line in (raw/'forms.tsv').open():
        if line.startswith('BB00381\t'):
            pin,k,*words=line.rstrip('\n').split('\t')
            if int(k) in (8,9,10):
                band.append(words)
    assert [len(b) for b in band]==[23,25,22]
    # Check that the separate letters and the written-out formula are the same
    # string without elongation marks and word spaces.
    def clean(words):
        return ''.join(words).replace('ـ','')
    assert all(clean(b[:19])==clean(b[19:]) for b in band)
    pins=meta[r['target']][1]
    a=meta[r['source']][2][int(r['start'])-1:int(r['start'])-1+18]
    rows=[]
    for j,(position,n) in enumerate(zip(addresses,a),1):
        z=j+int(r['word'])-1
        para=next(k for k,p in enumerate(pins) if p>=position)
        rows.append([j,z,'letter' if z<=19 else 'phrase_word',n,position-start,para,
                     position-pins[para-1],ids[position-1],h(w[position-1])])
    dump(out/'route88.csv','selection inscription_unit role advance cumulative paragraph word brl_anchor token_sha256',rows)
    result={'six_in_first_twelve':len(family),'suppliers':dict(Counter(x[1] for x in family)),
            'destinations':len({x[4] for x in family}),'positions':dict(Counter(x[6] for x in family)),
            'original':dict(Counter(x[7] for x in family)),'rival':dict(Counter(x[8] for x in family)),
            'exact_start':dict(Counter(x[7] for x in family if x[6]==1)),
            'identical_iqan_tokens':len(w),'separate_letters_available':19-int(r['word'])+1}
    (out/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(result)


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
