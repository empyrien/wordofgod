"""Repeat the positional comparison with the full Paris hand reading.
python3 -B paris.py RAW OUTPUT [PRIVATE_NOTES]
"""
from positions import *
from order import masks,lcs,matched,exact


def transcribed():
    result={}
    uncertain=set()
    leaves=[r for r in read(HERE/'list/lines.tsv') if r['copy']=='Paris']
    lines=(HERE/'list/paris.txt').read_text().splitlines()
    assert len(leaves)==len(lines)
    for r,line in zip(leaves,lines):
        key,names=line.split(' ',1)
        assert key==r['image']+r['side']
        cells=[t.split() for t in names.split('/')]
        assert list(map(len,cells))==list(map(int,r['starts_per_line']))
        for row in cells:
            for s in row:
                num=len(result)+1
                if s.endswith('?'):uncertain.add(num)
                result[num]=fold(s)
    assert set(result)==set(RANGE)
    return result,uncertain


def one(tag,seq,other):
    hits=[i for i in seq if seq[i]==other[i]]
    same=sum((Counter(seq.values()) & Counter(other.values())).values())
    print(tag,len(seq),len(hits),'common',same,'in order',lcs(masks(seq.values()),other.values()))


def main(raw,out,private=None):
    w=raw_text(raw,PIN)
    base,extra,link,p,rec=full(w)
    table={int(z['row']):z for z in read(MASTER)}
    expected={i:fold(t['closing_3']) for i,t in table.items()}
    paris,unc=transcribed()
    assert all(paris[i]==rec[i] for i in INSERTS)
    one('Paris and Summary',paris,expected)
    one('excluding doubtful and corresponding rows',{i:t for i,t in paris.items() if i not in unc},
        {i:t for i,t in expected.items() if i not in unc})
    one('Paris and filled PI',paris,rec)
    one('after first 38',dict(list(paris.items())[38:]),dict(list(expected.items())[38:]))
    places0=places()
    positions=[]
    for i,x in paris.items():
        positions.append(dict(position=i,source=places0['Paris'][i-1],unclear=int(i in unc),
                              agrees_PI=int(x==rec[i]) if i not in INSERTS else '',
                              agrees_summary=int(x==expected[i]),
                              other_summary_rows=' '.join(str(j) for j in RANGE if expected[j]==x and j!=i)))
    out.mkdir(exist_ok=True,parents=True)
    write(out/'paris.csv',' '.join(positions[0]),positions)
    checks=[]
    f=private.open('w') if private else None
    if f:
        for i in RANGE:
            if paris[i]!=expected[i] or paris[i]!=rec[i]:
                print('loc',i,places0['Paris'][i-1],paris[i],expected[i],rec[i],file=f)
    for row in read(HERE/'list/destinations.csv'):
        i,j=int(row['i']),int(row['heading'])
        if row['seen']!='2':continue
        actual=fold(w[int(row['begin'])][int(row['word'])-1]).removesuffix('ا')
        assert actual
        entry=dict(position=i,heading=j,doubtful=int(i in unc),agree=int(paris[i]==expected[i]))
        for tag,seq in [('summary',expected),('Paris',paris),('filled_PI',rec)]:
            for n,delta in [('earlier',-1),('same',0),('later',1)]:
                entry[f'{tag}_{n}']=int(seq.get(i+delta)==actual)
        assert entry['summary_same']==int(row['summary'])
        assert entry['filled_PI_same']==int(row['gap_only'])
        checks.append(entry)
        if f:print('gate',i,paris[i],expected[i],actual,entry['Paris_same'],entry['summary_same'],file=f)
    if f:f.close()
    write(out/'gates.csv',' '.join(checks[0]),checks)
    print('gate matches',{k:sum(r[k] for r in checks) for k in checks[0] if '_' in k})
    print('where different',Counter((r['Paris_same'],r['summary_same']) for r in checks if not r['agree']))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
