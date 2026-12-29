"""Pair archived masked responses by the exact generator.
python3 -B scoring.py RAW PATHS OUT
"""
from read import HERE,read,dump,Path,sys,Counter,defaultdict,write,packets


def main(raw,folder,out):
    rows={(j,r['key']):r for j in 'AB' for r in read(HERE/f'judgments/{j}.csv')}
    keys=[]
    grouped=defaultdict(dict)
    for data,line in packets(raw,folder):
        keys.append(data)
        j,n,k,h,arm=data[:5]
        r=rows[j,k]
        assert int(r['batch'])==n
        l,b,c,z=map(int,[r['left'],r['right'],r['continuity'],r['recognized']])
        assert l in range(4) and b in range(4) and c in (0,1) and z in (0,1)
        assert not c or min(l,b)>=2
        grouped[h,arm][j]=k,l,b,c,z
    assert len(keys)==len(rows)==len(set(row[2] for row in keys))==238 and len(grouped)==119
    results=[]
    counts=defaultdict(Counter)
    for (h,k),x in sorted(grouped.items()):
        a,l,b,c,z=x['A']
        d,r,s,y,v=x['B']
        left=int(min(l,r)>=2)
        right=int(min(b,s)>=2)
        item=dict(n=1,left=left,right=right,both=left*right,continuous=c*y,
                  single=int(c!=y),recognized=int(max(z,v)),A=c,B=y)
        for author in [h[:2],'all']:counts[k+'_'+author].update(item)
        results.append([h,k,a,d,l,b,c,r,s,y,z,v,left,right,left*right,c*y])
    out.mkdir()
    write(out,'key','judge batch key work rule one_based_words sha256',keys)
    write(out,'screen','work rule keyA keyB leftA rightA linkA leftB rightB linkB knownA knownB left right both linked',results)
    intact=counts['intact_all']['both']
    broken=counts['scrambled_all']['both']
    summary=dict(counts=counts,calibrated=intact>=6 and broken<=1)
    dump(out/'summary.json',summary)
    for k,d in sorted(counts.items()):
        if k.endswith('_all'):print(k,*(d[x] for x in 'n left right both continuous single'.split()))


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*(Path(p) for p in sys.argv[1:]))
