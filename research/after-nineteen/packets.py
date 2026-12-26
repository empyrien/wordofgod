"""Make two blind series from the locked readings. One-based output positions.
python3 -B packets.py RAW PRIVATE OUT
"""
from stream import words,records,alphabet,select,samples,write,HERE,Path,Counter,defaultdict,sha256,Random,csv,sys


def table(name):
    with (HERE/'stream'/(name+'.csv')).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def sha(text):return sha256(text.encode('utf8')).hexdigest()


def picks(raw):
    a=table('windows')
    hosts={r['work'] for r in a}
    assert len(hosts)==51
    windows=defaultdict(list)
    for x in a:windows[x['work'][:2],x['kind']].append(x)
    opts={(r['work'],r['kind'],int(r['first'])):r for r in table('clouds')}
    v,t=alphabet(raw)
    by={}
    forms=words(raw,hosts)
    for h,f,l,b,w in records(raw,('BH','BB')):
        if h not in hosts:continue
        assert len(forms[h])==len(w)
        ix,x,alt=select(v,w)
        by[h]=samples(h,w,ix,alt)
    seen=[]
    for h in sorted(hosts):
        for k in ('actual','alternative'):
            ix=by[h][k]
            p=[]
            distinct=[]
            for start in (1,7):
                row=opts[h,k,start]
                p.extend(ix[start+int(j)-2] for j in row['permutation'])
                distinct.append(int(row['distinct']))
            seen.append((h,'arranged',k,1,distinct,p))
    for (a,k),rr in sorted(windows.items()):
        for r in sorted(rr,key=lambda r:(-int(r['score']),r['work']))[:8]:
            h=r['work']
            start=int(r['start'])
            ix=by[h][k][start-1:start+11]
            assert list(map(int,r['one_based_words'].split()))==[j+1 for j in ix[:6]]
            seen.append((h,'ranked',k,start,[],ix))
    for a in ('BB','BH'):
        for h in sorted(x for x in hosts if x[:2]==a)[:4]:
            ix=by[h]['ordinary'][:12]
            seen.append((h,'calibration','continuous',1,[],ix[:]))
            Random('control-19-'+h).shuffle(ix)
            seen.append((h,'calibration','shuffled',1,[],ix))
    assert len(seen)==182
    for h,test,k,start,ties,pos in seen:
        assert len(pos)==len(set(pos))==12
        pieces=[forms[h][j][2] for j in pos]
        yield (h,test,k,start,' '.join(map(str,ties)),' '.join(str(i+1) for i in pos),
               ' '.join(pieces[:6])+'  ◇  '+' '.join(pieces[6:]))


def packets(raw):
    groups=defaultdict(list)
    for row in picks(raw):groups[row[0]].append(row)
    for who in 'AB':
        rng=Random('read19-'+who)
        batches=[[] for _ in range(8)]
        for h,group in sorted(groups.items(),key=lambda t:(-len(t[1]),sha(who+t[0]))):
            order=group[:]
            rng.shuffle(order)
            ix=sorted(range(8),key=lambda i:(len(batches[i]),rng.random()))
            assert len(order)<=len(ix)
            for i,item in zip(ix,order):batches[i].append(item)
        for i,b in enumerate(batches,1):
            rng.shuffle(b)
            for j,item in enumerate(b):
                code=sha(f'19|{who}|{i}|{j}')[:8]
                line=code+'  '+item[-1]
                yield [who,i,code,*item[:-1],sha(line)],line


def main(raw,private,out):
    private.mkdir()
    out.mkdir()
    keys=[]
    lines=defaultdict(list)
    for row,line in packets(raw):
        keys.append(row)
        lines[row[0]+str(row[1])].append(line)
    assert len(keys)==len(set(k[2] for k in keys))==364
    for name,s in lines.items():
        (private/(name+'.txt')).write_text('\n'.join(s)+'\n',encoding='utf8')
    write(out,'key','judge batch key work test kind start distinct one_based_words sha256',keys)
    print({k:len(v) for k,v in lines.items()})


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*(Path(p) for p in sys.argv[1:]))
