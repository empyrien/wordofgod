"""Learn the two numbers and repeat the entire choice under negative controls.
python3 -B transfer.py RAW PANEL OUT [randomizations]
Requires numpy.
"""
from observations import read,alphabet,dump,Path,sys,Counter,defaultdict,key,write,SPECIAL,freq
import numpy as np


def center(cells,take):
    """Pool sparse cells as specified. Reference means use all matching rows."""
    target=np.empty(len(cells))
    waiting=np.ones(len(cells),bool)
    for width in range(6,2,-1):
        lookup={}
        group=np.array([lookup.setdefault(t[:width],len(lookup)) for t in cells])
        n=np.bincount(group,weights=take)
        use=waiting & ((n[group]>=5) | (width==3))
        target[use]=width
        waiting[use]=False
        yield group,n,use
    assert not waiting.any()


def residual(data,where,table):
    answer=np.zeros_like(data)
    for group,n,use in table:
        for column in range(data.shape[0]):
            mu=np.bincount(group,weights=data[column]*where)/np.maximum(n,1)
            answer[column,use]=data[column,use]-mu[group[use]]
    answer[:,~where]=0
    return answer


def coefficients(original):
    letters='ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
    k={c:i for i,c in enumerate(letters)}
    k.update({'ء':0,'ة':4,'پ':1,'چ':2,'ژ':6,'گ':10,'ؤ':5,'ئ':9,'ٴ':0})
    values=np.array([(i%9+1)*10**(i//9) for i in range(28)])
    comp=np.zeros((len(original),28),np.int32)
    for i,f in enumerate(original):
        for t in f:comp[i,k[t]]+=1
    return comp,values.astype(np.int32)


def mode(x):
    d=Counter(x)
    return min(d,key=lambda k:(-d[k],k))


class Panel:
    def __init__(self,raw,panel):
        data=read(panel/'panel.csv')
        self.rows=data
        v,f=alphabet(raw)
        col=lambda name:np.array([int(r[name]) for r in data])
        self.w=col('form')
        self.S=np.array([r['split'] for r in data])
        self.lang=np.array([r['lang'] for r in data])
        self.n=col('families')
        self.prev=col('previous')
        self.D,self.E,self.T=(self.S==s for s in 'DET')
        self.ar=self.lang=='ar'
        self.named=col('number')
        self.y=np.stack([col('N'),col('V')])/self.n
        self.z=np.stack([col('prev_N'),col('prev_V')])/np.maximum(1,self.prev)
        self.cells=[tuple(r[t] for t in ('split','lang','tag','length','freq','initial')) for r in data]
        self.ordinary=list(center(self.cells,self.n>0))
        self.dy=self.correct(self.y)
        self.dz=residual(self.z,self.prev>0,list(center(self.cells,self.prev>0)))
        lookup={}
        inverse=[]
        rows=defaultdict(list)
        for i,t in enumerate(self.w):
            sort=key(f[t])
            ix=lookup.setdefault(sort,len(lookup))
            rows[ix].append(i)
            inverse.append(ix)
        self.inverse=np.array(inverse)
        self.comp,self.values=coefficients(list(lookup))
        numeric=self.comp@self.values
        assert np.array_equal(numeric[self.inverse],self.named)
        self.number=numeric
        # Permute at the level of the anagram class, keeping all its rows together.
        strata=defaultdict(list)
        marker=[]
        for j,li in rows.items():
            first=li[0]
            side=int(self.D[first])
            assert all(self.D[i]==self.D[first] for i in li)
            block=(side,data[first]['length'],mode([data[i]['tag'] for i in li]),freq(self.n[li].sum()))
            strata[block].append(j)
            marker.append([any(self.D[i] for i in li),any(self.E[i] for i in li)])
        self.strata=[np.array(li) for k,li in sorted(strata.items()) if len(li)>1]
        self.movable=np.zeros(len(lookup),bool)
        for li in self.strata:
            if len(set(numeric[li]))>1:self.movable[li]=True
        self.U,self.W=np.array(marker).T

    def correct(self,y):
        return residual(y,self.n>0,self.ordinary)

    def change(self,which,gen):
        if which=='letters':
            p=gen.permutation
            return self.comp@np.r_[p(self.values[:9]),p(self.values[9:18]),p(self.values[18:])]
        assert which=='types'
        alt=self.number.copy()
        for li in self.strata:
            alt[li]=gen.permutation(alt[li])
        return alt

    def fit(self,group_numbers,dy=None):
        if dy is None:dy=self.dy
        value=group_numbers[self.inverse]
        lim=int(np.max(value))+1
        hist=lambda x:np.bincount(x,minlength=lim)
        d,e,ar=self.D,self.E,self.ar
        available=(hist(group_numbers[self.U])>=5)&(hist(group_numbers[self.W])>=5)
        for flag in (d&ar,d&~ar,e&ar,e&~ar):available &= hist(value[flag])>0
        choices=np.flatnonzero(available)
        if len(choices)<2:return value,choices,None,None
        denom=hist(value[d])+10
        mu=np.array([np.bincount(value[d],weights=z[d],minlength=lim)/denom for z in dy])
        return value,choices,choose(mu,choices),mu


def choose(mu,options):
    # The best pair with distinct indices uses one of the best two of each kind.
    x,y=[options[np.argsort(-np.round(row[options],14),kind='stable')[:2]] for row in mu]
    return min(((int(i),int(j)) for i in x for j in y if i!=j),
               key=lambda p:(-round(mu[0,p[0]]+mu[1,p[1]],14),p))


def assess(value,selected,where,dy):
    if selected is None:return None
    i,j=selected
    a=where&(value==i)
    b=where&(value==j)
    if not a.any() or not b.any():return None
    diff=dy[:,a].mean(axis=1)-dy[:,b].mean(axis=1)
    return dict(T=float((diff[0]-diff[1])/2),N=float(diff[0]),V=float(-diff[1]),
                n_N=int(a.sum()),n_V=int(b.sum()))


def randomize(p,n,selected,truth):
    gen=np.random.default_rng(915361)
    null=[]
    counts={}
    for kind in ('letters','types'):
        greater=0
        empty=0
        scores=[]
        for i in range(n):
            val,choices,guess,_=p.fit(p.change(kind,gen))
            t=assess(val,guess,p.E,p.dy)
            if t is None:
                empty+=1
                null.append([kind,i+1,len(choices),'','',''])
                continue
            if t['T']>=truth-1.e-12:greater+=1
            scores.append(t['T'])
            null.append([kind,i+1,len(choices),*guess,round(t['T'],10)])
        counts[kind]=dict(n=n,at_least=greater,unavailable=empty,
                          median=float(np.median(scores)) if scores else None,
                          p=(greater+empty+1)/(n+1))
        print(kind,counts[kind],flush=True)
    return counts,null


def plants(p,values,choices,repeats=200):
    gen=np.random.default_rng(9911)
    out=[]
    result={}
    for percent in (0,20,50,100):
        restored=0
        effects=[]
        for trial in range(repeats):
            labels=tuple(int(v) for v in gen.choice(choices,2,replace=False))
            y=p.y.copy()
            for k,number in enumerate(labels):
                ii=np.flatnonzero(values==number)
                changed=gen.binomial(p.n[ii],percent/100)
                fraction=changed/p.n[ii]
                n0,n1=np.rint(y[:,ii]*p.n[ii]).astype(int)
                removed0=gen.hypergeometric(n0,p.n[ii]-n0,changed)
                left=p.n[ii]-n0
                removed1=gen.hypergeometric(n1,np.maximum(1,left)-n1,changed-removed0)
                y[:,ii]-=np.vstack([removed0,removed1])/p.n[ii]
                y[k,ii]+=fraction
            assert y.min()>-1.e-12 and y.sum(axis=0).max()<1+1.e-12
            r=p.correct(y)
            val,_,picked,_=p.fit(p.number,r)
            fit=assess(val,picked,p.E,r)
            effects.append(fit['T'])
            exact=labels==picked
            restored+=int(exact)
            out.append([percent,trial+1,*labels,*picked,int(exact),round(fit['T'],10)])
        result[percent]=dict(success=restored,n=repeats,median_T=float(np.median(effects)))
    return result,out


def run(raw,folder,out,n):
    p=Panel(raw,folder)
    val,q,chosen,mu=p.fit(p.number)
    summary=dict(eligible=len(q),selected=chosen,movable_rows=float(p.movable[p.inverse].mean()),
                 movable_groups=float(p.movable.mean()))
    print(summary,flush=True)
    out.mkdir()
    for s,mask in [('D',p.D),('E',p.E),('T',p.T)]:
        for lang,m in [('any',mask),('ar',mask&p.ar),('fa',mask&~p.ar)]:
            summary[s+'_'+lang]=assess(val,chosen,m,p.dy)
            summary[s+'_'+lang+'_reverse']=assess(val,chosen,m&(p.prev>0),p.dz)
            summary[s+'_'+lang+'_uncentered']=assess(val,chosen,m,p.y)
            print(s,lang,summary[s+'_'+lang],flush=True)
    overview=[]
    for number in sorted(set(q)|set(SPECIAL)|set(val[p.D])):
        mask=val==number
        for s,panel in [('D',p.D),('E',p.E),('T',p.T)]:
            keep=mask&panel
            a=int(keep.sum())
            d=len(set(p.inverse[keep]))
            scores=[round(x,10) for x in p.dy[:,keep].mean(axis=1)] if a else ['','']
            learned=[round(x,10) for x in mu[:,number]] if s=='D' and mu is not None else ['','']
            overview.append([number,s,int(number in q),a,d,int((keep&p.ar).sum()),p.n[keep].sum(),
                             *np.rint((p.y[:,keep]*p.n[keep]).sum(axis=1)).astype(int),*scores,*learned])
    write(out,'values','number split eligible types anagrams ar_types families_summed N V adjN adjV learnN learnV',overview)
    if chosen:
        summary['plants'],trials=plants(p,val,q)
        print(summary['plants'],flush=True)
        write(out,'plants','percent replicate N V guessed_N guessed_V recovered T',trials)
        summary['nulls'],null=randomize(p,n,chosen,summary['E_any']['T'])
        write(out,'nulls','null replicate eligible N V T',null)
    dump(out/'summary.json',summary)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    run(*(Path(p) for p in sys.argv[1:4]),int(sys.argv[4]) if len(sys.argv)>4 else 1999)
