"""Stress-test continuity using decoys from the same donor Tablet.
python3 -B insertion_within.py RAW /tmp/insert-eval OUT
"""
from insertion_controls import (Stream,trial,Path,sys,write,np,Eval,inputs,
                               positions,role,test,draws,pools,bisect_left)


class Matched(Stream):
    def pair(self,shapes,rng,seams):
        self.ends=np.r_[0,np.flatnonzero(self.left==1)+1]
        assert self.ends[-1]==len(self.words)
        offset=rng.integers(len(self.words)//4)
        x=[];d=[];starts=[];other=[];miss=0
        for k in shapes:
            v=self.pos[k];j=bisect_left(v,offset);n=k[2]
            while True:
                assert j<len(v),'stream exhausted'
                start=int(v[j])
                b=start+self.left[start]
                a=self.ends[bisect_left(self.ends,b)-1]
                i,p,q,t=np.searchsorted(v,[a,start-n+1,start+n,b])
                size=(p-i)+(t-q)
                if size:break
                j+=1;miss+=1
            pick=rng.integers(size)
            h=int(v[i+pick if pick<p-i else q+pick-(p-i)])
            assert a<=h and h+n<=b and (h+n<=start or h>=start+n)
            starts.append(start);other.append(h)
            x.append(self.words[start:start+n].tolist())
            d.append(self.words[h:h+n].tolist())
            offset=start+n+3
        stops=np.array([t+len(z)for t,z in zip(starts,x)])
        touch=sum(int(bisect_left(starts,a+len(z))>np.searchsorted(stops,a,side='right'))
                  for a,z in zip(other,d))
        return x,d,dict(**self.gaps(x,starts,seams),skipped=miss,overlap=touch,
                        same=sum(a==b for a,b in zip(x,d)))


def arm_trials(ev,classes,sources,rows,arm):
    z,seams=positions(rows,arm)
    shapes=[tuple(int(r[k])for k in ('opening','closing','n'))for r in z]
    strata=pools([(a,b,n.bit_length())for a,b,n in shapes])
    seed={'short':271111,'long':271112}[arm]
    rng=np.random.default_rng(seed)
    for i in range(1,101):
        info=dict(order=arm,seed=seed,trial=i,sites=len(z),joins=len(seams))
        base=Matched(sources,classes,shapes,rng)
        x,d,detail=base.pair(shapes,rng,seams)
        yield dict(**info,kind='plant',**detail,**trial(ev,x,d,rng,strata,seams))
        wrong=[x[k]for k in draws(strata,len(x),rng,1)[0][0]]
        yield dict(**info,kind='shuffle',**trial(ev,wrong,d,rng,strata,seams))
        both,t=base.connected([k for y in shapes for k in (y,y)],rng)
        pairs=[(both[2*j+p],both[2*j+1-p])for j,p in enumerate(rng.integers(2,size=len(x)))]
        a,b=zip(*pairs)
        twice=[(2*j,2*j+2)for j,_ in seams]+[(2*j+1,2*j+3)for j,_ in seams]
        yield dict(**info,kind='topic',**base.gaps(both,t,twice),**trial(ev,a,b,rng,strata,seams))
        shuffled=Matched(sources,classes,shapes,rng,True)
        y,h,extra=shuffled.pair(shapes,rng,seams)
        yield dict(**info,kind='eights',**extra,**trial(ev,y,h,rng,strata,seams))
        if i%20==0:print(arm,i,flush=True)


def run(raw,prog,out):
    rows,fit,donor=inputs(raw,out)
    test(prog,fit,donor)
    ev=Eval(prog,fit,donor)
    classes=np.array([role('Ara',w)for w in ev.lookup],dtype=np.int8)
    sources=[np.array([ev.lookup[w]for w in x],dtype=np.int32)for x in donor]
    all_rows=[];summary=[]
    try:
        for arm in ('short','long'):
            all_rows.extend(arm_trials(ev,classes,sources,rows,arm))
            for kind in ('plant','shuffle','topic','eights'):
                x=[r for r in all_rows if r['order']==arm and r['kind']==kind]
                assert len(x)==100
                gap=kind!='shuffle'
                t=sum(r['detected']for r in x)
                detail={k:sum(r[k]for r in x)if k in x[0]else ''for k in ('skipped','overlap','same')}
                d=dict(order=arm,kind=kind,n=len(x),detected=t,
                       order_pass=sum(r['order_p']<=.0125 for r in x),
                       swap_pass=sum(r['swap_p']<=.0125 for r in x),
                       broken=sum(r['broken']for r in x)if gap else '',
                       possible=sum(r['connected']+r['broken']for r in x)if gap else '',
                       mean_extra=round(float(np.mean([r['mean_extra']for r in x])),4)if gap else '',
                       passed=int(t>=80 if kind=='plant'else t<=5),**detail)
                print(d,flush=True);summary.append(d)
            write(out/'insertion-within-trials.csv',all_rows)
            write(out/'insertion-within.csv',summary)
    finally:ev.close()


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
