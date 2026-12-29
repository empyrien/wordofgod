"""Calibration conditional on observable rates, with independent outcomes in each trial.
python3 -B sensitivity.py RAW PANEL OUT [workers]
"""
from transfer import (Panel,center,assess,residual,read,np,dump,Path,sys,write,Counter,
                      defaultdict,alphabet,key)
from observations import works,first_uses
from multiprocessing import get_context


def resampling(p):
    # Each row has a contiguous range of potential donors within the concatenated array.
    order=[]
    lo=np.zeros(len(p.w),int)
    hi=lo.copy()
    for groups,n,requested in p.ordinary:
        by=defaultdict(list)
        for i,g in enumerate(groups):
            if p.prev[i]:by[g].append(i)
        needed=np.flatnonzero(requested)
        for g in np.unique(groups[needed]):
            t=needed[groups[needed]==g]
            li=by[g]
            assert n[g]>=5 and len(li)>0
            lo[t]=len(order)
            order.extend(li)
            hi[t]=len(order)
    assert np.all(hi>lo)
    return lo,hi,np.array(order)


def init(raw,panel):
    global p,back,pool,q,values
    p=Panel(raw,panel)
    back=list(center(p.cells,p.prev>0))
    pool=resampling(p)
    values,q,chosen,_=p.fit(p.number)
    assert chosen==(245,306)


def null(kind,t,dy,g):
    beats=0
    for i in range(1999):
        val,_,pair,_=p.fit(p.change(kind,g),dy)
        label=assess(val,pair,p.E,dy)
        beats+=int(label is None or label['T']>=t-1.e-12)
        if beats>=20:return beats,i+1,False
    return beats,1999,True


def simulation(it):
    dose,k=it
    gen=np.random.default_rng(257142+k)
    lo,hi,order=pool
    draw=order[gen.integers(lo,hi)]
    y=p.y[:,draw]
    z=p.z[:,draw]
    z[:,p.prev==0]=0
    targets=tuple(int(t) for t in gen.choice(q,2,replace=False))
    active=gen.random(len(p.number))<.25 if dose=='subset' else np.ones(len(p.number),bool)
    level=.20 if dose=='subset' else float(dose)/100
    for i,n in enumerate(targets):
        mask=(values==n)&active[p.inverse]
        y[:,mask]*=1-level
        y[i,mask]+=level
    dy=p.correct(y)
    dz=residual(z,p.prev>0,back)
    _,_,chosen,_=p.fit(p.number,dy)
    obs=assess(values,chosen,p.E,dy)
    directions=[assess(values,chosen,m,dy)['T'] for m in (p.E&p.ar,p.E&~p.ar)]
    prior=assess(values,chosen,p.E&(p.prev>0),dz)
    t=obs['T']
    both=min(obs['N'],obs['V'])>0
    row=[dose,k+1,*targets,*chosen,int(targets==chosen),round(t,9),int(both),
         *[round(u,9) for u in directions],round(prior['T'],9) if prior else '']
    if t<.05 or not both or min(directions)<=0 or not prior or prior['T']>=t:
        return row+['',0,'',0,0]
    rng=np.random.default_rng(915361)
    a,n,passes=null('letters',t,dy,rng)
    if not passes:return row+[a,n,'',0,0]
    b,m,passes=null('types',t,dy,rng)
    return row+[a,n,b,m,int(passes)]


def simulate(raw,panel,out,workers):
    todo=[(s,t) for t in range(100) for s in ['0','5','20','subset']]
    with get_context('spawn').Pool(workers,initializer=init,initargs=(raw,panel)) as proc:
        result=[]
        for r in proc.imap_unordered(simulation,todo,chunksize=1):
            result.append(r)
            if len(result)%50==0:print('Scored',len(result),flush=True)
    counts=defaultdict(Counter)
    for r in result:
        counts[r[0]].update(dict(n=1,recovered=r[6],passes=r[-1],
                                 recovered_and_passes=r[6]*r[-1],gate=int(r[13]>0)))
    out.mkdir()
    write(out,'trials','dose replicate targetN targetV pickedN pickedV recovered T both ar fa prior hits1 runs1 hits2 runs2 passes',sorted(result))
    dump(out/'summary.json',counts)
    print(counts)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    a,b,c=map(Path,sys.argv[1:4])
    init(a,b)
    print('One background trial',simulation(('0',0)),flush=True)
    simulate(a,b,c,int(sys.argv[4]) if len(sys.argv)>4 else 3)
