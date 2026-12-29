"""Power for a fixed list of shapes, without reading any actual insertion or join.
c++ -std=c++17 -O3 insertion_eval.cpp -o /tmp/insert-eval
python3 -B insertion_controls.py RAW /tmp/insert-eval OUT
"""
from insertion_eval import Path,sys,read,write,np,Eval,inputs,positions,role,test,draws,pools
from bisect import bisect_left


class Stream:
    def __init__(self,sources,classes,shapes,rng,eights=False):
        x=[];b=[]
        for i in rng.permutation(len(sources)):
            z=sources[i]
            if eights:
                limit=len(z)//8*8
                z=np.concatenate([rng.permutation(z[:limit].reshape(-1,8)).ravel(),z[limit:]])
            x.append(z)
            b.append(np.arange(len(z),0,-1,dtype=np.int32))
        self.words=np.concatenate(x)
        self.left=np.concatenate(b)
        self.pos={}
        tags=classes[self.words]
        for a,b,n in dict.fromkeys(shapes):
            self.pos[a,b,n]=np.flatnonzero((self.left>=n)&(tags==a)&(np.roll(tags,1-n)==b))
            assert len(self.pos[a,b,n])

    def connected(self,shapes,rng):
        offset=rng.integers(len(self.words)//4)
        words=[];starts=[]
        for k in shapes:
            v=self.pos[k];j=bisect_left(v,offset)
            assert j<len(v),'stream exhausted'
            start=int(v[j]);n=k[2]
            words.append(self.words[start:start+n].tolist())
            starts.append(start)
            offset=start+n+3
        return words,starts

    def independent(self,shapes,rng):
        items=[]
        for k in shapes:
            choices=self.pos[k]
            a=choices[rng.integers(len(choices))]
            items.append(self.words[a:a+k[2]].tolist())
        return items

    def gaps(self,x,starts,seams):
        same=[];extra=[]
        for i,j in seams:
            a,b=starts[i],starts[j]
            extra.append(b-a-len(x[i])-3)
            same.append(int(a+self.left[a]>b))
        assert min(extra)>=0
        return dict(connected=sum(same),broken=len(seams)-sum(same),
                 median_extra=float(np.median(extra)),mean_extra=round(float(np.mean(extra)),6),
                 max_extra=max(extra),contiguous=sum(d==0 for d in extra))


def trial(ev,x,d,rng,groups,seams,k=399):
    seq,flip=draws(groups,len(x),rng,k)
    (a,b,h,j),single=ev.send(x,d,seams,seq,flip)
    p=(1+h)/(1+k);q=(1+j)/(1+k)
    return dict(score=round(a,9),other=round(b,9),order_ge=h,swap_ge=j,
                order_p=p,swap_p=q,detected=int(max(p,q)<=.0125))


def power(ev,classes,sources,rows,arm):
    z,seams=positions(rows,arm)
    shapes=[tuple(int(r[k])for k in ('opening','closing','n'))for r in z]
    strata=pools([(a,b,n.bit_length())for a,b,n in shapes])
    seed={'short':271011,'long':271012}[arm]
    rng=np.random.default_rng(seed)
    for i in range(1,101):
        info=dict(order=arm,seed=seed,trial=i,sites=len(z),joins=len(seams))
        base=Stream(sources,classes,shapes,rng)
        x,s=base.connected(shapes,rng)
        d=base.independent(shapes,rng)
        yield dict(**info,kind='plant',**base.gaps(x,s,seams),**trial(ev,x,d,rng,strata,seams))
        indices=draws(strata,len(x),rng,1)[0][0]
        wrong=[x[k]for k in indices]
        yield dict(**info,kind='shuffle',**trial(ev,wrong,d,rng,strata,seams))
        both,t=base.connected([k for y in shapes for k in (y,y)],rng)
        order=rng.integers(2,size=len(x))
        pairs=[(both[2*j+p],both[2*j+1-p])for j,p in enumerate(order)]
        a,b=zip(*pairs)
        twice=[(2*j,2*j+2)for j,_ in seams]+[(2*j+1,2*j+3)for j,_ in seams]
        yield dict(**info,kind='topic',**base.gaps(both,t,twice),**trial(ev,a,b,rng,strata,seams))
        mixed=Stream(sources,classes,shapes,rng,True)
        y,u=mixed.connected(shapes,rng)
        yield dict(**info,kind='eights',**mixed.gaps(y,u,seams),**trial(ev,y,d,rng,strata,seams))
        if i%10==0:print(arm,i,flush=True)


def run(raw,prog,out):
    rows,fit,donor=inputs(raw,out)
    test(prog,fit,donor)
    ev=Eval(prog,fit,donor)
    classes=np.array([role('Ara',w)for w in ev.lookup],dtype=np.int8)
    sources=[np.array([ev.lookup[w]for w in x],dtype=np.int32)for x in donor]
    all_rows=[];summary=[]
    try:
        for arm in ('short','long'):
            for line in power(ev,classes,sources,rows,arm):all_rows.append(line)
            for kind in ('plant','shuffle','topic','eights'):
                x=[r for r in all_rows if r['order']==arm and r['kind']==kind]
                assert len(x)==100
                gap=kind!='shuffle'
                t=sum(r['detected']for r in x)
                d=dict(order=arm,kind=kind,n=len(x),detected=t,
                       order_pass=sum(r['order_p']<=.0125 for r in x),
                       swap_pass=sum(r['swap_p']<=.0125 for r in x),
                       broken=sum(r['broken']for r in x)if gap else '',
                       possible=sum(r['connected']+r['broken']for r in x)if gap else '',
                       mean_extra=round(float(np.mean([r['mean_extra']for r in x])),4)if gap else '',
                       passed=int(t>=80 if kind=='plant'else t<=5))
                print(d,flush=True);summary.append(d)
            write(out/'insertion-trials.csv',all_rows)
            write(out/'insertion-power.csv',summary)
    finally:ev.close()


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
