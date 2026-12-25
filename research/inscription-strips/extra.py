"""Inspect six unscored selections after every single clear mark, including rivals."""
from collections import defaultdict
from pathlib import Path
import sys,csv
from study import S,HERE
from grade import tally
sys.path.insert(0,str(HERE.parent/'number-readings'))
from whole_editions import library


def extra(raw,volumes,out):
    _,reads=tally()
    selected={r[1] for r in reads if r[3] in ('order','rival') and 'Y' in r[4]}
    assert len(selected)==5
    routes={r['id']:r for r in S.read(HERE/'routes.csv') if r['id'] in selected}
    items=sorted(selected,key=lambda k:S.h('after/'+k))
    chosen=[dict(r,source='BB00381') for r in routes.values()]
    meta,forms=S.load(raw,chosen)
    edition,ids=next((w,ids) for name,w,ids in library(volumes) if name=='fa1')
    assert forms['BH00002']==edition and len(edition)==35753
    offsets={(r['route'],r['arm']):r for r in S.read(HERE/'lookup.csv') if r['route'] in selected}
    samples={}
    for k,r in routes.items():
        t=r['target']
        p,base=int(r['paragraph']),int(r['base'])
        stop=meta[t][1][p]
        windows=sorted(range(base+1,stop-22),key=lambda u:S.h('intact/'+k+'/'+str(u)))
        a=windows[0]
        b=next((z for z in windows if abs(z-a)>=24),windows[1])
        samples[k]=[(t,n) for n in range(a,a+24)],[(t,n) for n in range(b,b+24)]
    out.mkdir()
    table=[]
    detail=[]
    cards=defaultdict(list)
    for i,k in enumerate(items):
        r=routes[k]
        p,base,t=int(r['paragraph']),int(r['base']),r['target']
        seq={}
        if int(r['available'])>=24:
            for arm in ('order','rival'):
                ref=offsets[k,arm]
                x=S.ints(ref['offsets'])+S.ints(r['positions'])[18:24]
                seq[arm]=[(t,n+base) for n in x]
                text=' '.join(forms[t][base+n-1] for n in x[:18])
                assert S.h(text)==ref['sha256']
                if t=='BH00002':
                    for j,u in enumerate(x,1):
                        detail.append([k,arm,j,u,base+u,ids[base+u-1]])
        seq['prose']=samples[k][0]
        seq['other']=samples[k][1][:18]+samples[items[(i+1)%5]][1][18:]
        for j,arm in enumerate(sorted(seq,key=lambda a:S.h('mask/'+k+'/'+a))):
            text=' '.join(forms[pin][n-1] for pin,n in seq[arm])
            assert len(text.split())==24
            cards[j+1].append((k,arm,text))
    assert len(cards)==4
    for j,data in sorted(cards.items()):
        for tag in 'ab':
            name='d'+str(j)+tag
            folder=out/name
            folder.mkdir()
            (folder/'read.txt').write_bytes((HERE/'extra.txt').read_bytes())
            with (folder/'cards.txt').open('x') as f:
                for n,(k,a,t) in enumerate(sorted(data,key=lambda v:S.h(name+'/'+v[0])),1):
                    print(n,t,file=f)
                    table.append([name,n,k,a,S.h(t)])
    S.dump(out/'ids.csv','deck id route arm sha256',table)
    S.dump(out/'anchors.csv','route arm word relative absolute anchor',detail)


if __name__=='__main__':
    extra(*map(Path,sys.argv[1:]))
