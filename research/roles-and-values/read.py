"""Mask every chosen twelve.
python3 -B read.py RAW PATHS PRIVATE
"""
from observations import HERE,read,dump,Path,sys,Counter,defaultdict,write
from stream import words,Random,sha256


def digest(s):return sha256(s.encode('utf8')).hexdigest()


def paths(folder):
    rr=read(folder/'paths.csv')
    kept={(r['work'],r['rule']):r for r in rr if r['kept']=='1'}
    chosen=[]
    for r in read(folder/'shortlist.csv'):
        h,k=r['work'],r['rule']
        s=kept[h,k]
        assert s['first']==r['first']
        pos=list(map(int,s['one_based_words'].split()))
        chosen.append((h,k,pos[:12]))
    for au in ('BH','BB'):
        for h in sorted(h for h,k in kept if h.startswith(au) and k=='rank')[:4]:
            p=list(range(19,31))
            chosen.append((h,'intact',p[:]))
            Random('19-role-positive-'+h).shuffle(p)
            chosen.append((h,'scrambled',p))
    return chosen


def packets(raw,folder):
    chosen=paths(folder)
    rows=defaultdict(list)
    for h,k,pos in chosen:rows[h].append((h,k,pos))
    ws=words(raw,set(rows))
    for judge in 'AB':
        gen=Random('readrole-'+judge)
        bins=[[] for _ in range(6)]
        for h,q in sorted(rows.items(),key=lambda t:(-len(t[1]),digest(t[0]+judge))):
            seq=q[:]
            gen.shuffle(seq)
            ix=sorted(range(len(bins)),key=lambda i:(len(bins[i]),gen.random()))
            assert len(q)<=len(ix)
            for i,r in zip(ix,seq):bins[i].append(r)
        for n,b in enumerate(bins,1):
            gen.shuffle(b)
            for j,(h,k,pos) in enumerate(b):
                key=digest(f'gram|{judge}|{n}|{j}')[:8]
                assert len(pos)==len(set(pos))==12 and max(pos)<=len(ws[h])
                t=[ws[h][i-1][2] for i in pos]
                line=key+'  '+' '.join(t[:6])+'  ◇  '+' '.join(t[6:])
                yield [judge,n,key,h,k,' '.join(map(str,pos)),digest(line)],line


def prepare(raw,folder,dest):
    series=defaultdict(list)
    for row,line in packets(raw,folder):
        series[row[0]+str(row[1])].append(line)
    dest.mkdir()
    for name,lines in series.items():
        (dest/(name+'.txt')).write_text('\n'.join(lines)+'\n',encoding='utf8')
    (dest/'rubric.txt').write_bytes((HERE.parent/'after-nineteen/rubric.txt').read_bytes())
    print({k:len(v) for k,v in series.items()})


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    prepare(*(Path(p) for p in sys.argv[1:]))
