"""Secondary questions. How much location information is needed? What if lines break differently?"""
from ribbon import *

def buckets(model,lines,key,side,width):
    """Supply the true width AND which bucket contains the first letter.
    Width 1 means complete location information. All possible starts equiprobable.
    """
    spans=[];banks=[];prior=[];outside=0.;known=0
    for line,targets in zip(lines,key):
        start,end,_=targets[side]
        n=max(1,end-start);lo=min(start,len(line)-n)//width*width
        cand=[(i,i+n)for i in range(lo,min(lo+width,len(line)-n+1))]
        assert cand
        if start<end:
            assert (start,end)in cand
            outside+=1/len(cand);known+=1
        prior.append([1/len(cand)]*len(cand)+[0.]*(width-len(cand)))
        cand+=[cand[-1]]*(width-len(cand))
        spans.append(cand)
        banks.append([line[a:b] for a,b in cand])
    return spans,np.array(prior),model.table(banks),outside,known

def shifted(lines,case,n):
    bar=np.r_[0,np.cumsum(list(map(len,lines)))]
    p=bar.copy()
    if case=='even':p=np.rint(np.linspace(0,bar[-1],18)).astype(int)
    else:
        rng=np.random.default_rng(814018+n)
        a=rng.permutation(np.arange(1,17))
        d=rng.choice([-1,1],16)
        for i in range(int(case)):p[a[i]]+=d[i]*5
    roll=''.join(lines)
    return [roll[a:b]for a,b in zip(p,p[1:])],p-bar,bar

def damage(model,n,lines,gold,part):
    for case in [0,2,5,16,'even']:
        new,dev,bar=shifted(lines,case,n)
        for k,side in enumerate(SIDES):
            first,second,_=choose(*prep(model,new,k))
            for tag,pred in [('geometry',first),('joins',second)]:
                exact=overlap=sel=goldlen=contained=0
                for i,((a,b),key) in enumerate(zip(pred,gold)):
                    c,e,_=key[k]
                    a+=dev[i];b+=dev[i]
                    contained+=int(dev[i]<=c<e<=len(lines[i])+dev[i+1])
                    exact+=int((a,b)==(c,e))
                    overlap+=max(0,min(b,e)-max(a,c));sel+=b-a;goldlen+=e-c
                yield dict(phase=part,canvas=n,side=side,model=tag,damage=case,
                         breaks_moved=int(np.count_nonzero(dev)),sum_error=sum(abs(dev)),
                         available=contained,exact=exact,overlap=overlap,target=goldlen,
                         selected=sel,f1=round(2*overlap/(sel+goldlen),5))

def run_aids(raw,out,part):
    pages,gold,_=material(part)
    model=Join(ab(raw))
    out.mkdir(exist_ok=True);ranks=[];pos=[];moved=[];totals=defaultdict(list)
    for n,lines in pages.items():
        order=orders(n)
        for side,label in enumerate(SIDES):
            for width in [1,2,3,5,9]:
                spans,prior,edges,flat,known=buckets(model,lines,gold[n],side,width)
                _,after,s=choose(spans,prior,edges)
                scores=evidence(prior,edges,order)
                assert abs(scores[0]-s)<1.e-9
                name=f'bucket-{width}'
                totals[name].append(scores)
                ranks.extend(ranked(scores,part,n,label,name))
                row=report(n,part,name,side,lines,gold[n],after)
                pos.append(dict(row,uniform_expected=round(flat,6),known=known))
                if width==1 and known==17:assert row['edit']==0 and row['exact']==17
        moved.extend(damage(model,n,lines,gold[n],part))
    for name,values in sorted(totals.items()):
        ranks.extend(ranked(np.sum(values,axis=0),part,'pooled','both',name))
        print(name,sum(z['exact']for z in pos if z['model']==name),
              round(sum(z['uniform_expected']for z in pos if z['model']==name),1),
              *(z['rank']for z in ranks[-2:]),flush=True)
    save(out/f'{part}-aids.csv',pos)
    save(out/f'{part}-aided-order.csv',ranks)
    save(out/f'{part}-reflow.csv',moved)

if __name__=='__main__':
    run_aids(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
