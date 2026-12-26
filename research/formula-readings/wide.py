"""Re-score each permitted word using the other author's numerical context.
python3 -B wide.py RAW OUT EXECUTABLE
Compile wide_counts.cpp with c++ -O3 -std=c++17. Python 3.12, NumPy 2.
"""
from pathlib import Path
import csv,sys,hashlib,subprocess
from collections import defaultdict,Counter
import numpy as np
from missing import allowed,primary,write
from four_values import alphabet,GROUPS


def select(raw):
    large=allowed(raw)
    meta=list(csv.DictReader((raw/'records.csv').open()))
    fam={r['family']for r in meta if r['pin'] in large}
    small={}
    for r in sorted(meta,key=lambda r:(-int(r['words']),r['pin'])):
        if (r['pin'][:2]in GROUPS and r['family']not in fam and
                int(r['words'])>=500 and int(r['paragraphs'])>=8):
            small.setdefault(r['family'],r['pin'])
    test=set(small.values())
    assert Counter(h[:2]for h in test)==dict(BH=1284,BB=243,AB=352)
    return large,test


def offset(h,p,n):
    key=hashlib.sha256(f'{h}/{p}'.encode()).digest()
    return 2+int.from_bytes(key,'big')%(n-4)


def train(ps):
    freq=Counter(); context=defaultdict(Counter); seen=set()
    for _,w in ps:
        freq.update(w)
        for z in [w,w[::-1]]:
            side=z is w
            for i in range(1,len(z)):
                context[side,z[i-1]][z[i]]+=1
                if i>=2:context[side,z[i-2],z[i-1]][z[i]]+=1
        seen.update(zip(w,w[1:],w[2:]))
    return freq,context,seen


def prompts(h,group,ps,encode):
    freq,context,triples=train(ps)
    for p,w in ps:
        if len(w)<5:continue
        j=offset(h,p,len(w))
        exclude,local,seen=train([(p,w)])
        size=freq.total()-len(w)
        if not size:raise ValueError('empty work')
        left=(w[j-2],w[j-1]);right=(w[j+2],w[j+1])
        one=context[True,left[-1]]-local[True,left[-1]]
        two=context[True,*left]-local[True,*left]
        rev=context[False,right[-1]]-local[False,right[-1]]
        both=context[False,*right]-local[False,*right]
        triple=(left[-1],w[j],right[-1])
        known=bool(context[True,left[-1],w[j]][right[-1]]-local[True,left[-1],w[j]][right[-1]])
        d1=one.total()+5;d2=two.total()+5
        d3=rev.total()+5;d4=both.total()+5
        def order(u):
            q=(freq[u]-exclude[u])/size
            l=(two[u]+5*((one[u]+5*q)/d1))/d2
            r=(both[u]+5*((rev[u]+5*q)/d3))/d4
            return (-l*r/q,u)
        words=sorted((x for x in freq if freq[x]>exclude[x]),key=order)
        rank=words.index(w[j]) if w[j]in words else -1
        row=dict(work=h,p=p,j=j+1,seen=int(known),n=len(words),truth=rank)
        yield row,(*encode([left[-1],right[-1]]),group),np.asarray(encode(words),dtype=np.int32)


def build(raw):
    large,small=select(raw)
    vocab={}
    def encode(words):return [vocab.setdefault(t,len(vocab))for t in words]
    pools=[[],[]];questions=[];rows=[];options=[]
    offset=0
    for h,f,l,ps in primary(raw):
        g=GROUPS.index(h[:2])
        if h in large and g<2:
            for _,w in ps:
                if len(w)>2:pools[g].append(np.asarray(encode(w),dtype=np.int32))
        if h not in small:continue
        for r,a,b in prompts(h,g,ps,encode):
            rows.append(r)
            questions.append((*a,offset,offset+len(b)))
            offset+=len(b)
            options.append(b)
    src=[np.concatenate([np.lib.stride_tricks.sliding_window_view(w,3) for w in pool])for pool in pools]
    print('Works',len(small),'positions',len(rows),'choices',offset,'vocabulary',len(vocab),
          'sources',*[len(s)for s in src],flush=True)
    return list(vocab),src,np.array(questions,dtype=np.int32),np.concatenate(options),rows,small


def transmit(exe,src,q,options,tables,count):
    with subprocess.Popen([str(exe.resolve())],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as proc:
        def send(x):proc.stdin.write(np.ascontiguousarray(x,dtype=np.int32).tobytes())
        for z,t in enumerate(tables):
            if z==0:
                send([len(t),len(q),len(src[0]),len(src[1]),len(options),count])
                for arr in (*src,q,options):send(arr)
            send(t);proc.stdin.flush()
            data=proc.stdout.read(8*len(q))
            if len(data)!=8*len(q):raise RuntimeError("short result")
            yield np.frombuffer(data,dtype=np.int32).reshape(-1,2)
        assert z+1==count
        proc.stdin.close()
        assert proc.wait()==0


def independent(val,src,q,options):
    # Index outside triples by the two values. Python recounts the entire
    # eligible vocabulary without using the compiled count arrays.
    interested={(int(val[l]),int(val[r]))for l,r,*_ in q}
    donors=defaultdict(Counter)
    for g,pool in enumerate(src):
        for a in range(0,len(pool),20000):
            bank=pool[a:a+20000]
            for (i,u,j),(l,b,r)in zip(bank.tolist(),val[bank].tolist()):
                if (l,r)in interested:donors[l,r][i,u,j,g]+=1
    out=[]
    for a,b,g,x,y in q.tolist():
        words=Counter();nums=Counter()
        for (i,u,j,k),n in donors[val[a],val[b]].items():
            if g==k or i==a or j==b:continue
            words[u]+=n;nums[val[u]]+=n
        top=rank=0
        for z,t in enumerate(options[x:y].tolist()):
            s=nums[val[t]]-words[t]
            if s>top:rank,top=z,s
        out.append((rank,top))
    return np.array(out)


def reassign(a,n,count):
    rng=np.random.default_rng(261215)
    for j in range(count):
        m=np.concatenate([rng.permutation(v)for v in [n[:9],n[9:18],n[18:]]])
        yield a@m


def collect(rows,null,works):
    rng=np.random.default_rng(2789)
    for label in GROUPS:
        these=[r for r in rows if r['work'][:2]==label]
        for unseen in (0,1):
            x=[r for r in these if not unseen or not r['seen']]
            per={w:0 for w in sorted(works) if w.startswith(label)}
            won=lost=0
            for r in x:
                change=int(r['truth']==r['number'])-int(r['truth']==0)
                won+=change==1;lost+=change==-1;per[r['work']]+=change
            gain=won-lost
            arr=np.array(list(per.values()))
            ci=np.percentile(np.concatenate([arr[rng.integers(len(arr),size=(200,len(arr)))].sum(axis=1)
                        for _ in range(100)]),[2.5,97.5])
            tag=label+('_unseen'if unseen else '')
            p=(1+sum(r[tag]>=gain for r in null))/(1+len(null))
            yield dict(group=label,unseen=unseen,works=len(per),positions=len(x),
                 available=sum(r['truth']>=0 for r in x),usual=sum(r['truth']==0 for r in x),
                 exact=sum(r['truth']==r['number']for r in x),supported=sum(r['support']>0 for r in x),
                 reverse=sum(r['truth']==r['reverse']for r in x),length=sum(r['truth']==r['length']for r in x),
                 changed=sum(r['number']!=0 for r in x),won=won,lost=lost,gain=gain,
                 family_win=int((arr>0).sum()),family_loss=int((arr<0).sum()),
                 low=ci[0],high=ci[1],p=p,adjusted=min(1.,p*3))


def run(raw,out,exe):
    vocab,src,q,options,rows,small=build(raw)
    a,n=alphabet(vocab)
    val=a@n
    z,=transmit(exe,src,q,options,[val],1)
    check=independent(val,src,q,options)
    assert np.array_equal(z,check)
    print('Agreed on',len(z),'complete choices',flush=True)
    backward,=transmit(exe,[s[:,::-1]for s in src],q,options,[val],1)
    # Repeated lengths have far more matches. Limit peak memory to one batch.
    length=[]
    for sub in np.array_split(q,48):
        first,last=int(sub[0,3]),int(sub[-1,4])
        part=sub.copy();part[:,3:]-=first
        y,=transmit(exe,src,part,options[first:last],[a.sum(axis=1)],1)
        length.extend(y[:,0].tolist())
    for r,b,l,(k,c)in zip(rows,backward[:,0].tolist(),length,z.tolist(),strict=True):
        r.update(number=k,support=c,reverse=b,length=l)
    write(out/'wide-choices.csv',rows)
    truth=np.array([r['truth']for r in rows])
    seen=np.array([r['seen']for r in rows],dtype=bool)
    null=[];runs=999
    for j,result in enumerate(transmit(exe,src,q,options,reassign(a,n,runs),runs),1):
        delta=(result[:,0]==truth).astype(int)-(truth==0)
        t=dict(draw=j)
        for g,label in enumerate(GROUPS):
            t[label]=int(delta[q[:,2]==g].sum())
            t[label+'_unseen']=int(delta[(q[:,2]==g)&~seen].sum())
        null.append(t)
        if j%250==0:print(j,flush=True)
    write(out/'wide-random.csv',null)
    write(out/'wide-summary.csv',list(collect(rows,null,small)))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
