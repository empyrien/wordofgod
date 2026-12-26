"""Aggregate each half and the logical connection independently.
python3 -B grade.py RAW OUTPUT
"""
from packets import packets,write,csv,HERE,Path,Counter,defaultdict,sys
import json


def main(raw,out):
    rows={}
    for j in 'AB':
        with (HERE/f'judgments/{j}.csv').open(encoding='utf8',newline='') as f:
            for r in csv.DictReader(f):rows[j,r['key']]=r
    keys=[]
    by=defaultdict(dict)
    for data,line in packets(raw):
        keys.append(data)
        j,n,k,h,g,arm=data[:6]
        r=rows[j,k]
        assert int(r['batch'])==n
        l,b,c,z=map(int,[r['left'],r['right'],r['continuity'],r['recognized']])
        assert l in range(4) and b in range(4) and c in (0,1) and z in (0,1)
        assert not c or min(l,b)>=2
        by[h,g,arm][j]=k,l,b,c,z
    assert len(keys)==len(rows)==len(set(row[2] for row in keys))==364 and len(by)==182
    results=[]
    counts=defaultdict(Counter)
    for (h,g,k),x in sorted(by.items()):
        a,l,b,c,z=x['A']
        d,r,s,y,v=x['B']
        left=int(min(l,r)>=2)
        right=int(min(b,s)>=2)
        item=dict(n=1,left=left,right=right,both=left*right,continuous=c*y,
                  single=int(c!=y),recognized=int(max(z,v)),A=c,B=y)
        for author in [h[:2],'all']:counts[g+'_'+k+'_'+author].update(item)
        results.append([h,g,k,a,d,l,b,c,r,s,y,z,v,left,right,left*right,c*y])
    out.mkdir()
    write(out,'key','judge batch key work test kind start distinct one_based_words sha256',keys)
    write(out,'screen','work test kind keyA keyB leftA rightA linkA leftB rightB linkB knownA knownB left right both linked',results)
    intact=counts['calibration_continuous_all']['both']
    broken=counts['calibration_shuffled_all']['both']
    summary=dict(counts=counts,calibrated=intact>=6 and broken<=1)
    (out/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
    print('Calibration',intact,broken,summary['calibrated'])
    for k,d in sorted(counts.items()):
        if k.endswith('_all'):print(k,*(d[x] for x in 'n left right both continuous single'.split()))


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*(Path(p) for p in sys.argv[1:]))
