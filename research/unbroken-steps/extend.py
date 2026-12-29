"""Six further selections for both openings, with no reset or change of rule."""
from pathlib import Path
import sys
from screen import h,read,load,replay,sites,HERE
from second import deal


def next_six(data,meta):
    selected={r['route']:r for r in read(HERE/'second-scores/pairs.csv') if r['basis']}
    assert len(selected)==22
    for r in data:
        i=r['id']
        if i not in selected:
            continue
        a,b=replay(r,meta)
        assert a[11:18]==b[11:18] and len(a)>=18
        tail=a[12:18]
        mix=sorted(tail,key=lambda k:h('second-tail/'+i+'/'+str(k)))
        arms={'order':a[:18],'rival':b[:18],'order_mix':a[:12]+mix,
              'rival_mix':b[:12]+mix}
        u=int(r['base'])+1+int(h('extend-control/'+i),16)%(int(r['size'])-17)
        p=list(range(u,u+18))
        scrambled=sorted(p,key=lambda j:h('extend-mix/'+i+'/'+str(j)))
        arms.update(prose=p,mixed=scrambled,tail=scrambled[:4]+p[4:])
        yield i,'comparison',r['target'],arms


if __name__=='__main__':
    raw,out=map(Path,sys.argv[1:])
    data=sites()
    meta,forms=load(raw,data)
    deal(next_six(data,meta),forms,out,'extend.txt',8,'extend-v1')
