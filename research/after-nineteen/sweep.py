"""Every unrearranged output sequence, including related witnesses. No word scoring.
python3 -B sweep.py RAW PRIVATE
"""
from stream import HERE,Path,sys,alphabet,words,records,samples,select,Random,defaultdict,sha256,Counter,csv


def digest(text):return sha256(text.encode('utf8')).hexdigest()


def read(path):
    with path.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))


def segments(positions):
    a=0
    while True:
        yield a,positions[a:a+48]
        if a+48>=len(positions):return
        a+=37


def inputs(raw):
    rows={r['work']:r for r in read(HERE/'stream/coordinates.csv') if int(r['selected'])>=6}
    primary={h for h,r in rows.items() if r['primary']=='1'}
    controls=set()
    plants=set()
    for who in ['BB','BH']:
        for n,k,s in [(12,8,controls),(24,4,plants)]:
            take=sorted(h for h in primary if h.startswith(who) and int(rows[h]['selected'])>=n)[:k]
            assert len(take)==k
            s.update(take)
    ws=words(raw,set(rows))
    values,forms=alphabet(raw)
    bins=defaultdict(list)
    for h,f,l,b,w in records(raw,('BH','BB')):
        if h not in rows:continue
        assert len(w)==len(ws[h])
        pos,alt,q=select(values,w)
        assert int(rows[h]['alternate_value'])==alt and len(pos)==len(q)
        label=int(h in primary)
        options=samples(h,w,pos,q)
        for name in ('actual','alternative','shuffle'):
            indices=options[name]
            ranges=list(segments(indices))
            for size in (6,8,12):
                assert all(any(a<=j and a+len(piece)>=j+size for a,piece in ranges) for j in range(len(indices)-size+1))
            for a,piece in ranges:bins[h,a].append((h,label,name,a+1,piece))

        if h in controls:
            start=len(w)//3
            ordinary=list(range(start,start+18))
            bins[h,0].append((h,label,'intact',1,ordinary[:]))
            Random('all19-control'+h).shuffle(ordinary)
            bins[h,0].append((h,label,'scrambled',1,ordinary))
        if h in plants:
            start=2*len(w)//3
            planted=options['shuffle'][:24]
            planted[6:18]=range(start,start+12)
            bins[h,0].append((h,label,'planted',1,planted))
    assert len(bins)==187 and sum(map(len,bins.values()))==601
    return bins,ws


def packets(raw):
    bins,ws=inputs(raw)
    for judge in 'AB':
        rng=Random('full19-read-'+judge)
        batches=[[] for _ in range(8)]
        loads=[0]*8
        previous=defaultdict(set)
        for (h,a),group in sorted(bins.items(),key=lambda t:(-len(ws[t[0][0]]),t[0])):
            seq=group[:]
            rng.shuffle(seq)
            indices=sorted(range(8),key=lambda i:(i in previous[h],loads[i],len(batches[i]),rng.random()))
            for i,row in zip(indices,seq):
                batches[i].append(row)
                loads[i]+=len(row[4])+10
            previous[h]=set(indices[:len(seq)])
        for n,b in enumerate(batches,1):
            rng.shuffle(b)
            for i,(h,label,name,start,piece) in enumerate(b):
                key=digest(f'full19|{judge}|{n}|{i}')[:8]
                line=key+'  '+' '.join(ws[h][j][2] for j in piece)
                assert len(line.split())==len(piece)+1
                yield [judge,n,key,h,label,name,start,len(piece),' '.join(str(t+1) for t in piece),digest(line)],line

if __name__=='__main__':
    raw,out=map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=True)
    batches=defaultdict(list)
    keys=set()
    for row,line in packets(raw):
        judge,n,key=row[:3]
        assert key not in keys
        keys.add(key)
        batches[f'{judge}{n}'].append(line)
    assert len(keys)==1202 and len(batches)==16
    for name,lines in batches.items():
        (out/(name+'.txt')).write_text('\n'.join(lines)+'\n',encoding='utf8')
    (out/'rubric.txt').write_bytes((HERE/'sweep-rubric.txt').read_bytes())
