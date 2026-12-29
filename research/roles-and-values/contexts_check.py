"""Recheck class contrasts with devotional contexts. Exclude shared families as a sensitivity.
python3 -B contexts_check.py RAW UD PANEL WALK OUT
"""
import csv
from observations import (read,alphabet,Path,sys,tagsets,write,works,first_uses,dump,LANGS,
                          Counter,defaultdict,freq)
from transfer import Panel,assess,randomize,center,residual,np
from stream import sign
import context


def other_labels(raw,forms):
    f=context.read_forms(raw)
    assert [f[i] for i in range(1,len(f)+1)]==forms[1:]
    labels={}
    for l in LANGS:
        train=context.collect(raw,f,l,'train')
        y=context.predict(l,train)
        labels[l]=[y[s][0] if s in y else '?' for s in forms]
    return labels


def scores(p,chosen):
    return {s:assess(p.named,chosen,m,p.dy) for s,m in [
            ('development',p.D),('evaluation',p.E),('Arabic',p.E&p.ar),
            ('Persian',p.E&~p.ar),('transfer',p.T)]}


def diagnostics(walk,avoid):
    paths=read(walk/'paths.csv')
    shortlist=read(walk/'shortlist.csv')
    keep={(r['work'],r['rule']):r for r in paths if r['kept']=='1'}
    comparisons=defaultdict(list)
    for (h,k),r in keep.items():
        if k!='rank' or h in avoid or h[:2]!='BB':continue
        for q in ['opposite','remapped','shuffle','ordinary']:
            for j in ['first','second']:
                comparisons[q+'_'+j].append(int(r[j])-int(keep[h,q][j]))
    ids=set()
    for a in ['BB','BH']:ids.update(sorted(h for h,k in keep if k=='rank' and h.startswith(a))[:4])
    common=[]
    excluded=[]
    for r in shortlist:
        h,k=r['work'],r['rule']
        if h in avoid:excluded.append([h,k])
        if h in ids:
            overlap=set(map(int,keep[h,k]['one_based_words'].split()[:12])) & set(range(19,31))
            if overlap:common.append([h,k,sorted(overlap)])
    return dict(control_overlap=common,shared_on_shortlist=excluded,
                exclusive_BB={k:sign(v) for k,v in sorted(comparisons.items())})


def main(raw,ud,panel,walk,out):
    meta=read(raw/'records.csv')
    related={r['family'] for r in meta if r['panel']=='BH'}&{r['family'] for r in meta if r['panel']=='BB'}
    omit={r['pin'] for r in meta if r['family'] in related and r['panel']=='BB'}
    p=Panel(raw,panel)
    v,f=alphabet(raw)
    lab=tagsets(ud,f)
    extra=other_labels(raw,f)
    indices={(r['split'],r['lang'],int(r['form'])):i for i,r in enumerate(p.rows)}
    y=np.zeros((4,len(p.rows)),int)
    n=p.n.copy()
    dropped=[]
    for s,h,l,b,w in works(raw):
        if l not in LANGS:continue
        if h in omit:dropped.append(h)
        for i,j,k,z in first_uses(w,b):
            a=indices.get((s,l,i))
            if a is None:continue
            t=extra[l][k]
            y[0,a]+=t=='N'
            y[1,a]+=t=='V'
            if h in omit:n[a]-=1
            else:
                role=lab[l][k]
                y[2,a]+=role=='N'
                y[3,a]+=role=='V'
    assert np.array_equal(y[2:,~p.T],np.rint(p.y[:,~p.T]*p.n[~p.T]))
    value,q,fixed,_=p.fit(p.number)
    active=n>=3
    alt_cells=[(*row[:4],str(freq(n[i])),row[5]) for i,row in enumerate(p.cells)]
    excl=residual(y[2:]/np.maximum(n,1),active,list(center(alt_cells,active)))
    no_shared=assess(p.named,fixed,p.T&active,excl)
    p.y=y[:2]/p.n
    p.dy=p.correct(p.y)
    val,q2,new,mu=p.fit(p.number)
    assert list(q2)==list(q)
    table=scores(p,new)
    original=scores(p,fixed)
    info=dict(related_families=sorted(related),omitted_representatives=dropped,
              rows_excluded=int(sum(~active)),uses_removed=int(sum(p.n-n)),
              reduced_strict_T=no_shared,walk=diagnostics(walk,omit),
              fixed_with_contexts=original,chosen_with_contexts=new,scores=table)
    print(info,flush=True)
    info['nulls'],trials=randomize(p,1999,new,table['evaluation']['T'])
    out.mkdir()
    write(out,'labels','split lang form N V',[[r['split'],r['lang'],r['form'],*y[:2,i]] for i,r in enumerate(p.rows)])
    write(out,'nulls','null replicate eligible N V T',trials)
    dump(out/'summary.json',info)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*(Path(s) for s in sys.argv[1:]))
