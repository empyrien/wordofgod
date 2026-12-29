"""Context follow-up on the same known alterations. No source text in the public deck.
python3 -B two_tracks_context.py RAW OUT PRIVATE [deck|judge]
"""
from two_tracks_triples import read,write,pick,digest,normalize,QUESTION,rearrange,Path,sys,Counter


def panels(raw,out,local):
    priors=read(out/'two-triple-scores.csv')
    chosen={(r['pin'],r['kind']):r['item']for r in priors if r['item']}
    chosen_rows={chosen[r['pin'],r['kind']]:r for r in read(out/'two-pair-fresh.csv')
                 if (r['pin'],r['kind'])in chosen}
    assert len(chosen_rows)==len(chosen)==90
    old={r['item']:r['label']for r in read(out/'two-triple-blind.csv')}
    targets={(r['pin'],r['p'])for r in chosen_rows.values()}
    bodies={}
    with (raw/'forms.tsv').open() as f:
        for l in f:
            if l[:2] not in ('BH','BB'):continue
            h,p,*q=l.split()
            if (h,p)in targets:bodies[h,p]=list(map(normalize,q))
    deck=[];rows=[]
    for j,id0 in enumerate(sorted(chosen_rows,key=lambda s:digest('27154'+s)),1):
        r=chosen_rows[id0]
        h,p,k=r['pin'],r['p'],r['kind']
        i=int(r['first'])-1
        w=bodies[h,p];y=w[i:i+12]
        assert len(y)==12 and i+12==int(r['last'])
        if k=='natural':z=y
        elif k=='middle':z=y[:2]+rearrange(y[2:-2],pick(h,k))+y[-2:]
        else:
            b={'pairs':2,'triples':3,'shuffled':1}[k]
            z=sum(rearrange([y[t:t+b]for t in range(0,len(y),b)],pick(h,k)),[])
        assert digest(' '.join(z))==r['sha256']
        left=w[max(i-12,0):i];right=w[i+12:i+24]
        s=' '.join(left+z+right)
        item=f'K{j:02}'
        deck.append(item+' '+s)
        rows.append(dict(item=item,prior=id0,panel=r['panel'],kind=k,old=old[id0],
                         pin=h,p=p,first=i+1-len(left),last=i+12+len(right),
                         left=len(left),right=len(right),start_changed=int(y[:2]!=z[:2]),
                         end_changed=int(y[-2:]!=z[-2:]),sha256=digest(s)))
    write(out/'two-context-deck.csv',rows)
    for i in range(0,len(deck),15):
        (local/f'flanks{i//15+1}.txt').write_text(QUESTION.replace('M01','K01')+
                 '\n\n'+'\n'.join(deck[i:i+15])+'\n')
    print(Counter((r['kind'],min(r['left'],r['right'])>0)for r in rows))


def judge(raw,out,local):
    rows=read(out/'two-context-deck.csv')
    ans=read(out/'two-context-blind.csv')
    assert Counter(r['item']for r in ans)==Counter(r['item']for r in rows)
    fan={r['item']:r['label']for r in ans}
    assert all(l in ('C','D','U')for l in fan.values())
    for r in rows:r['new']=fan[r['item']]
    stats=[]
    for panel in ['all','BB-ar','BH-ar','BH-fa']:
        for kind in ['natural','changed']:
            q=[r for r in rows if (panel=='all'or panel==r['panel'])
                  and (kind=='natural')==(r['kind']=='natural')]
            t=dict(panel=panel,kind=kind,n=len(q),
                   both=sum(min(int(r['left']),int(r['right']))>0 for r in q),
                   old=sum(r['old']=='C'for r in q),new=sum(r['new']=='C'for r in q),
                   kept=sum(r['old']==r['new']=='C'for r in q),
                   lost=sum(r['old']=='C'and r['new']!='C'for r in q),
                   gained=sum(r['old']!='C'and r['new']=='C'for r in q))
            stats.append(t);print(t)
    write(out/'two-context-judge.csv',stats)
    print('qualifies',stats[0]['new']>=27 and stats[1]['new']<=2 and stats[1]['kept']<=1)


if __name__=='__main__':{'deck':panels,'judge':judge}[sys.argv[4]](*map(Path,sys.argv[1:4]))
