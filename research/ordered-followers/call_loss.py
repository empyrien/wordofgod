"""Count opportunities to rejoin a reading after a single omission. python3 -B call_loss.py RAW OUT"""
from calibrate_call import c,raw_sets,plant,sys,csv,np,Path,Counter,dump,log2


def start_known(F,at,pi):
    t,label=at
    path=[]
    while t<len(F):
        if label in F[t]:
            path.append((t,label))
            label=pi[c.state(F[t][label])]
        t+=1
    return path


def evaluate(mode,host,F,pi,lift,marks,msg,rep,gone=None):
    target=[(t,l)for i,t,l,j,z in marks]
    setpos={(t,l)for i,t,l,j,z in marks if i not in mode}
    guided=set(start_known(F,target[0],pi))
    score,route=c.scan(F,pi,lift)
    found=set(route)
    assert all(F[t][l]==msg[i]for i,t,l,j,z in marks if i not in mode)
    n=len(marks)
    info=dict(rep=rep,mode='one'if gone is not None else 'five_percent')
    detail=dict(position='',state='',left='',returned='',delay='')
    if gone is not None:
        _,t,l,j,_=marks[gone]
        a,b=host[t][j],msg[gone]
        state='identical' if a==b else 'same_class' if c.state(a)==c.state(b) else 'changed'
        after=next((i-gone for i in range(gone+1,n) if target[i]in guided),None)
        detail=dict(position=gone+1,state=state,left=n-gone-1,returned=int(after is not None),delay=after or '')
        if state!='changed'and gone<n-1:assert after==1
    def acc(path):
        return sum((t,l) in path and F[t][l]==msg[i]for i,t,l,j,z in marks)
    return dict(**info,**detail,planted=len(setpos),guided=len(guided & setpos),found=len(found & setpos),
           guided_read=acc(guided),read=acc(found),length=len(route),net=round(score-log2(sum(map(len,F))),7))


def run(raw,out):
    fit,host,donor=raw_sets(raw)
    labels=c.choose_labels(fit)
    pi=(6,41,11,110)
    assert set(labels)==set(pi)
    lift=c.assoc(fit,1)
    markers=[]
    for source,bank in [('fit',fit),('host',host)]:
        tallies={l:Counter()for l in labels}
        for tab in bank:
            seen=set()
            for w in tab[:-1]:
                v=c.value(w)
                if v in labels and v not in seen:tallies[v][w]+=1;seen.add(v)
        for l in pi:
            tab=tallies[l];w,n=tab.most_common(1)[0]
            markers.append(dict(source=source,value=l,offers=tab.total(),spellings=len(tab),
                                top=w,top_n=n,other=tab.total()-n))
    dump(out/'call-markers.csv',markers)
    check=[r for r in csv.DictReader((out/'call-trials.csv').open())if r['n']=='64'and r['kind']=='prose']
    assert len(check)==20
    rg=np.random.default_rng(1)
    text=[w for tab in donor for w in tab[10:]]
    rows=[]
    for rep,reference in enumerate(check,1):
        i=int(rg.integers(len(text)-64));t=int(rg.integers(max(1,len(host)-128)))
        msg=text[i:i+64]
        z,marks=plant(host,msg,pi,t,rg)
        assert len(marks)==64
        F=c.table(z,labels)
        c.reorder(F,rg);c.relabel(F,rg)
        gone={i for i,_,_,_,planted in marks if not planted}
        first=evaluate(gone,host,F,pi,lift,marks,msg,rep)
        assert first['found']==int(reference['reached'])and first['net']==float(reference['net'])
        rows.append(first)
        for j,u,v,k,_ in marks:z[u][k]=msg[j]
        full=c.table(z,labels)
        clean=evaluate(set(),host,full,pi,lift,marks,msg,rep)
        clean['mode']='all'
        assert clean['guided']==64
        rows.append(clean)
        for j,u,v,k,_ in marks:
            trial=list(full)
            trial[u]=c.table([host[u]],labels)[0]
            rows.append(evaluate({j},host,trial,pi,lift,marks,msg,rep,j))
    dump(out/'call-loss.csv',rows)
    s=[]
    for key in ['all','five_percent','one','identical','same_class','changed']:
        q=[r for r in rows if key in (r['mode'],r['state'])]
        if not q:continue
        rest=[r for r in q if r['left']]
        times=[r['delay']for r in rest if r['delay']]
        stat=dict(mode=key,n=len(q),planted=sum(r['planted']for r in q),guided=sum(r['guided']for r in q),
               found=sum(r['found']for r in q),half=sum(r['found']>=32 for r in q),
               strong_half=sum(r['found']>=32 and r['net']>=10 for r in q),
               whole=sum(r['read']==64 for r in q),further=len(rest),rejoin=len(times),
               immediate=times.count(1),median=float(np.median(times))if times else '')
        s.append(stat);print(stat)
    dump(out/'call-loss-summary.csv',s)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
