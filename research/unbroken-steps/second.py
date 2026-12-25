"""Prepare the full comparison for the second reading, with no words past the 12th."""
from collections import defaultdict, Counter
import sys
from pathlib import Path
from screen import h,read,dump,load,replay,sites,HERE


def scramble(positions,tag):
    # Preserve runs of words that are already next to one another.
    blocks=[]
    for t in positions:
        if blocks and blocks[-1][-1]+1==t:
            blocks[-1].append(t)
        else:
            blocks.append([t])
    pick=sorted(range(len(blocks)),key=lambda k:h(tag+'/'+str(k)))
    if pick==sorted(pick):
        pick=pick[1:]+pick[:1]
    return [t for j in pick for t in blocks[j]]


def enumerate_arms(data,meta):
    votes=read(HERE/'counts/votes.csv')
    original_controls={v['route'] for v in votes if v['arm']=='prose'}
    flagged={v['route']:'screen' for v in read(HERE/'counts/possible.csv')}
    assert len(flagged)==65
    for v in votes:
        if v['arm'] in ['order','rival'] and v['vote']=='E':
            flagged.setdefault(v['route'],'early')
    assert len(flagged)==67
    other=[v['id'] for v in data if v['id'] not in flagged]
    for k in sorted(other,key=lambda i:h('both-no/'+i))[:16]:
        flagged[k]='neither'
    available=[i for i in other if i not in flagged and i not in original_controls]
    for i in sorted(available,key=lambda i:h('second-control/'+i))[:32]:
        flagged[i]='calibration'
    for r in data:
        i=r['id']
        if i not in flagged:
            continue
        if flagged[i]=='calibration':
            x=int(r['base'])+1+int(h('origin-2/'+i),16)%(int(r['size'])-11)
            p=list(range(x,x+12))
            mix=sorted(p,key=lambda j:h('mix-2/'+i+'/'+str(j)))
            yield i,flagged[i],r['target'],{'prose':p,'mixed':mix,'tail':mix[:4]+p[4:]}
        else:
            a,b=replay(r,meta)
            arms={}
            for arm,pos in zip(('order','rival'),(a,b)):
                arms[arm]=pos[:12]
                arms[arm+'_blocks']=scramble(pos[:12],'runs/'+i+'/'+arm)
            yield i,flagged[i],r['target'],arms


def deal(samples,forms,out,instructions,n,label):
    decksize=Counter()
    cards=defaultdict(list)
    for i,kind,pin,arms in samples:
        for arm,ps in arms.items():
            s=' '.join(forms[pin][t-1] for t in ps)
            assert len(s.split())==len(ps)
            cards[s].append((i,kind,arm,' '.join(map(str,ps))))
    texts=defaultdict(list)
    booked=defaultdict(set)
    rows=[]
    ids=set()
    for s in sorted(cards,key=lambda k:(-len(cards[k]),h(label+'/assign/'+k))):
        avoid=set().union(*(booked[p[0]] for p in cards[s]))
        open_=[j for j in range(n) if j not in avoid]
        d=min(open_,key=lambda j:(decksize[j],h(label+'/deck/'+s+str(j))))
        tag='r%02d'%(d+1)
        code=str(10000000+int(h(label+'/ID/'+s),16)%90000000)
        assert code not in ids
        ids.add(code)
        for r in cards[s]:
            rows.append([*r,tag,code,h(s)])
            booked[r[0]].add(d)
        decksize[d]+=1
        texts[tag].append(code+' '+s+'\n')
    out.mkdir()
    for k,lines in sorted(texts.items()):
        p=out/k
        p.mkdir()
        (p/'cards.txt').write_text(''.join(sorted(lines)))
        (p/'read.txt').write_bytes((HERE/instructions).read_bytes())
    dump(out/'key.csv','route panel arm global_one_based deck card sha256',sorted(rows))
    print(len(rows),'roles',len(ids),'distinct cards',dict(decksize))


if __name__=='__main__':
    raw,out=map(Path,sys.argv[1:])
    data=sites()
    meta,forms=load(raw,data)
    deal(enumerate_arms(data,meta),forms,out,'second.txt',16,'second-v1')
