"""Generate direct, unranked readings and verify every original address."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import csv
import gzip
import json
import sys

HERE=Path(__file__).resolve().parent
TABLE=HERE.parent/'number-readings/paragraphs/sites.csv.gz'
CHECK='76441a3ede6681b488d73dc02af6c110590b80ac18dfa44375073dbb4345e479'
NPACK=128


def h(s):
    return sha256(s.encode('utf8')).hexdigest()


def read(p):
    with p.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def dump(p,header,rows):
    with p.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def sites():
    assert sha256(TABLE.read_bytes()).hexdigest()==CHECK
    with gzip.open(TABLE,'rt',encoding='utf8') as f:
        rows=[r for r in csv.DictReader(f) if len(r['continuous'].split())>=18]
    assert len(rows)==9257 and len({r['id'] for r in rows})==len(rows)
    return rows


def load(raw,routes):
    needs={r[k] for r in routes for k in ('source','target')}
    targets={r['target'] for r in routes}
    metadata={}
    values={}
    with (raw/'forms-index.tsv').open(encoding='utf8') as f:
        for s in f:
            i,n,_=s.rstrip('\n').split('\t')
            values[i]=int(n)
    with (raw/'records.tsv').open(encoding='utf8') as f:
        for s in f:
            if s.partition(' ')[0] not in needs:
                continue
            p=s.split()
            n=int(p[4])
            ends=[0]+list(map(int,p[5:n+5]))
            v=tuple(values[i] for i in p[n+6:])
            assert len(v)==int(p[n+5])==ends[-1]
            metadata[p[0]]=p[1],ends,v
    assert needs==metadata.keys()
    forms=defaultdict(list)
    with (raw/'forms.tsv').open(encoding='utf8') as f:
        for s in f:
            if s.partition('\t')[0] not in targets:
                continue
            pin,para,*w=s.rstrip('\n').split('\t')
            forms[pin].extend(w)
            assert len(forms[pin])==metadata[pin][1][int(para)]
    assert forms.keys()==targets
    return metadata,forms


def rival(steps):
    label='continuous/permute/'+','.join(map(str,steps))+'/'
    movable=[j for j,x in enumerate(steps) if j!=0 and x!=1]
    order=sorted(movable,key=lambda j:h(label+str(j)))
    out=list(steps)
    for j,k in zip(movable,order):
        out[j]=steps[k]
    assert out[0]==steps[0] and sorted(out)==sorted(steps)
    assert [x==1 for x in out]==[x==1 for x in steps]
    return out


def ints(s):
    return list(map(int,s.split()))


def replay(r,metadata):
    fam,s_ends,v=metadata[r['source']]
    pin,ends,w=metadata[r['target']]
    i=int(r['start'])-1
    assert fam==r['family'] and fam!=pin==r['target']
    assert s_ends[int(r['source_paragraph'])-1]+int(r['word'])-1==i
    j=int(r['paragraph'])
    base=ends[j-1]
    assert int(r['base'])==base and ends[j]-base==int(r['size'])
    pos=[]
    running=0
    for x in v[i:i+24]:
        running+=x
        if x<=0 or running>len(w)-base:
            break
        pos.append(running)
    assert pos==ints(r['continuous']) and pos[11]<=int(r['size'])
    assert list(v[i:i+12])==ints(r['steps'])[:12]
    assert pos[:12]==ints(r['positions'])[:12]
    original=[base+t for t in pos]
    other=[base+t for t in accumulate(rival(v[i:i+12]))]+original[12:]
    assert original[0]==other[0] and original[11:]==other[11:]
    return original,other


def sample(routes,meta,forms):
    controls={r['id'] for r in sorted(routes,key=lambda r:h('check/'+r['id']))[:640]}
    for r in routes:
        i=r['id']
        a,b=replay(r,meta)
        words=forms[r['target']]
        arms={'order':a[:12],'rival':b[:12]}
        if i in controls:
            u=int(h('start/'+i),16)%(int(r['size'])-11)+int(r['base'])+1
            p=list(range(u,u+12))
            mix=sorted(p,key=lambda j:h('mix/'+i+'/'+str(j)))
            arms.update(prose=p,mixed=mix,tail=mix[:4]+p[4:])
        for arm,ps in arms.items():
            text=' '.join(words[t-1] for t in ps)
            assert len(text.split())==12
            yield i,arm,' '.join(map(str,ps)),text


def assemble(raw,out):
    out.mkdir()
    routes=sites()
    meta,forms=load(raw,routes)
    data=list(sample(routes,meta,forms))
    distinct=sorted({r[3] for r in data},key=lambda s:h('unranked/v1/'+s))
    key={s:i+1 for i,s in enumerate(distinct)}
    dump(out/'lookup.csv','route arm global_one_based card sha256',
         ((r,k,p,key[s],h(s)) for r,k,p,s in data))
    summary=[]
    for j in range(NPACK):
        label=f'p{j+1:03}'
        t=out/label
        t.mkdir()
        deck=distinct[j::NPACK]
        text=''.join(f'{key[s]} {s}\n' for s in deck)
        (t/'cards.txt').write_text(text,encoding='utf8')
        (t/'read.txt').write_bytes((HERE/'read.txt').read_bytes())
        summary.append([label,len(deck),h(text)])
    dump(out/'decks.csv','packet size sha256',summary)
    counts=dict(sites=len(routes),unique=len(distinct),roles=dict(Counter(x[1] for x in data)),
                steps=len({tuple(r['steps'].split()[:12]) for r in routes}),
                unique_openings=len({r[3] for r in data if r[1]=='order'}),
                unique_rivals=len({r[3] for r in data if r[1]=='rival'}),
                available_24=sum(len(r['continuous'].split())==24 for r in routes),
                families=len({r['family'] for r in routes}),
                destinations=len({r['target'] for r in routes}),
                paragraphs=len({(r['target'],r['paragraph']) for r in routes}))
    print(counts)
    (out/'totals.json').write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    assemble(*map(Path,sys.argv[1:3]))
