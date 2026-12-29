"""Generate de-identified packets locally. Raw words remain outside version control.
python3 -B transition.py RAW PRIVATE OUT
"""
from material import HERE,table,written,store,U,Path,sys
from ranking import stable,permutations
from random import Random
from hashlib import sha256
from collections import Counter,defaultdict


def sha(x):return sha256(x.encode()).hexdigest()


def generate(raw):
    chosen={r['host']:int(r['n']) for r in table(HERE/'ranks/groups.csv')
            if r['panel']=='transfer' and r['model']=='J' and r['unique_true']=='1' and int(r['n'])>=3}
    assert len(chosen)==14
    slots=table(HERE/'samples/slots.csv')
    paragraphs=written(raw,chosen)
    scores={(r['host'],int(r['slot'])-1,int(r['alternative'])-1):int(r['J']) for r in table(HERE/'ranks/matrix.csv')}
    pieces=[]
    for h,n in sorted(chosen.items()):
        rows=[r for r in slots if r['host']==h][:n]
        entire=sum(paragraphs[h].values(),[])
        bodies=[entire[int(x['gap_start']):int(x['gap_end'])] for x in rows]
        assert all(len(b)>=60 for b in bodies)
        hashes=[stable(tuple(map(U.letters,b))) for b in bodies]
        orders=sorted(permutations(range(n)),key=lambda p:(-sum(scores[h,k,j] for k,j in enumerate(p)),tuple(hashes[j] for j in p)))
        assert orders[0]==tuple(range(n))
        for i in range(n-1):
            alt=next(p[p.index(i)+1] for p in orders if p.index(i)<n-1 and p[p.index(i)+1]!=i+1)
            for label,j in [('order',i+1),('rival',alt),('shuffled',i+1)]:
                tail=bodies[i][-24:]
                head=bodies[j][:24]
                if label=='shuffled':Random('notice-order-shuffle'+h+str(i)).shuffle(head)
                pieces.append((h,i+1,j+1,label,int(rows[i]['gap_end'])-24,int(rows[j]['gap_start']),tail,head))
        half=len(bodies[0])//2
        cut=int(rows[0]['gap_start'])+half
        pieces.append((h,1,1,'control',cut-24,cut,bodies[0][half-24:half],bodies[0][half:half+24]))
    assert Counter(x[3] for x in pieces)=={'order':34,'rival':34,'shuffled':34,'control':14}
    return pieces


def packets(raw):
    parts=generate(raw)
    for who in 'AB':
        # Balance batches, keep a left half and its alternatives in separate judgments.
        rng=Random('assignment-26-'+who)
        groups=defaultdict(list)
        for r in parts:groups[' '.join(r[-2])].append(r)
        bins=[[] for _ in range(6)]
        for l in sorted(groups,key=lambda t:(-len(groups[t]),sha(who+t))):
            batch=groups[l]
            rng.shuffle(batch)
            indices=sorted(range(6),key=lambda i:(len(bins[i]),rng.random()))
            assert len(batch)<=6
            for i,piece in zip(indices,batch):bins[i].append(piece)
        for i,b in enumerate(bins,1):
            rng.shuffle(b)
            for j,x in enumerate(b,1):
                h,a,c,t,left,right,w,z=x
                code=sha(f'boundaries|{who}|{i}|{j}')[:8]
                assert len(w)==len(z)==24
                line=code+'  '+' '.join(w)+'  ◇  '+' '.join(z)
                yield [who,i,code,h,a,c,t,left,right,sha(line)],line


def main(raw,private,out):
    private.mkdir()
    out.mkdir()
    bins=defaultdict(list)
    keys=[]
    for key,line in packets(raw):
        bins[key[0]+str(key[1])].append(line)
        keys.append(key)
    for name,lines in bins.items():
        (private/(name+'.txt')).write_text('\n'.join(lines)+'\n',encoding='utf8')
    assert len(keys)==len({k[2] for k in keys})==232
    U.write(out,'key.csv','judge batch key host before after type left_word right_word sha256',keys)
    print({name:len(lines) for name,lines in bins.items()})


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled.')
    main(*(Path(p) for p in sys.argv[1:]))
