"""Measure the order of a string of letters before word division, unspaced-plan.md.
python3 -B unspaced.py RAW COLLECTION OUT PRIVATE
The private folder must exist. No raw readings are committed.
"""
from pathlib import Path
from itertools import groupby
from collections import defaultdict
from hashlib import sha256
import csv,sys,random
import numpy as np
import pen

SEED=27142
N=19999
ALPH='ابجدهوزحطيكلمنسعفصقرشتثخذضظغپچژگةء'
SIZE=len(ALPH)
BYTE={ord(c):i for i,c in enumerate(ALPH)}
FOLD=str.maketrans('ؤئۀہەھۃےۥۦ','ويههههةيوي')
LANG=('ar','fa')
assert SIZE==len(set(ALPH))


def clean(t):
    return ''.join(c for c in pen.normalize(t).translate(FOLD)if ord(c)in BYTE)


def encoded(s):
    # Integer indices, never a text encoding used in a stored reading.
    return np.frombuffer(s.translate(BYTE).encode('latin-1'),dtype=np.uint8).astype('i')


def read(p):
    with p.open()as f:return list(csv.DictReader(f))


def write(p,y):
    with p.open('w',newline='')as f:
        g=csv.DictWriter(f,fieldnames=list(y[0]),lineterminator='\n')
        g.writeheader();g.writerows(y)


def digest(s):return sha256(s.encode('utf-8')).hexdigest()


def rng(seed):
    return np.random.default_rng([SEED,int(digest(seed)[:14],16)])


def samples(raw,targets=('AB','BH')):
    meta={q['pin']:q for q in read(raw/'records.csv')}
    used={m['family']for m in meta.values()if m['panel']in ('BH','BB')}
    longest={}
    for h,m in meta.items():
        if m['panel']not in targets:continue
        if m['panel']=='AB'and m['family']in used:continue
        key=m['panel'],m['family']
        entry=(-int(m['words']),h)
        longest[key]=min(entry,longest.get(key,entry))
    want={h for _,h in longest.values()if meta[h]['lang']in LANG}
    with (raw/'forms.tsv').open()as f:
        for h,lines in groupby(f,key=lambda t:t[:7]):
            if h in want:
                pp=[(int(p),s)for l in lines if l.count('\t')>1 for k,p,t in [l.split('\t',2)]if(s:=clean(t))]
                if pp:yield h,meta[h]['lang'],pp


def counts(pp):
    # Each start contributes all available histories through three letters.
    bins=[np.zeros(SIZE**i,np.int64)for i in range(1,5)]
    lines='\0'.join(pp)
    a=encoded(lines.replace('\0','ا'))
    mask=np.frombuffer(lines.replace('\0','\1').translate({**BYTE,1:SIZE}).encode('latin-1'),dtype='u1')!=SIZE
    reg=a.copy();good=mask.copy()
    for k in range(4):
        if k:
            reg=reg[:-1]*SIZE+a[k:];good=good[:-1]&mask[k:]
        bins[k]=np.bincount(reg[good],minlength=SIZE**(k+1)).reshape(-1,SIZE)
    return bins


def estimates(bins):
    base=(bins[0]+0.5)/(bins[0].sum()+SIZE/2)
    probs=base
    weights=[np.zeros(SIZE,'i')]
    for k in range(1,4):
        c=bins[k]
        p=np.tile(probs,(SIZE,1))
        probs=(c+12*p)/(c.sum(axis=1)[:,None]+12)
        assert np.max(np.abs(probs.sum(axis=1)-1))<1e-9
        weights.append(np.rint(np.log(probs/base)*1_000_000).astype('i').ravel())
    return weights


class Model:
    def __init__(self,books):
        self.weights=[estimates(counts(books[x]))for x in LANG]

    def evaluate(self,a):
        # Each history is counted once. Integer micro-nats keep ties exact.
        n,m=a.shape
        res=np.zeros((2,n),dtype='l')
        if m>=4:
            c=((a[:,:-3]*SIZE+a[:,1:-2])*SIZE+a[:,2:-1])*SIZE+a[:,3:]
            for j in (0,1):
                res[j]=self.weights[j][3][c].sum(axis=1,dtype=np.int64)
        c=a[:,0]
        for k in range(1,min(3,m)):
            c=c*SIZE+a[:,k]
            for j in (0,1):res[j]+=self.weights[j][k][c]
        return res

    def reference(self,s):
        a=encoded(s).tolist();result=[]
        for l in self.weights:
            total=0
            for j in range(len(a)):
                h=0
                for x in a[max(j-3,0):j+1]:h=h*SIZE+x
                total+=int(l[min(j,3)][h])
            result.append(total)
        return result

    def test(self,s,key,num=N):
        x=encoded(s);r=rng(key)
        alt=self.evaluate(x.reshape(1,-1))[:,0]
        true=alt.max()
        assert self.reference(s)==list(alt)
        vals=dict(score=int(true),lang=LANG[int(alt.argmax())])
        for k in [1,2]:
            hit=0
            for start in range(0,num,4096):
                a=np.tile(x,(min(4096,num-start),1))
                for j in range(k):
                    sl=a[:,j::k]
                    r.permuted(sl,axis=1,out=sl)
                hit+=int((self.evaluate(a).max(axis=0)>=true).sum())
            vals['exceed'+str(k)]=hit
        vals['p']=(1+max(vals['exceed1'],vals['exceed2']))/(1+num)
        return vals


def check():
    a=counts(['ابجده','وز'])
    assert [int(z.sum())for z in a]==[7,5,3,2]
    assert a[1][4,5]==0 and a[1][5,6]==1
    b=Model({'ar':['ببببا','بببا'],'fa':['با','با']})
    assert b.test('اباباباب','test',41)['exceed2']==41
    assert b.test('ا'*20,'same',47)['p']==1
    for k in range(1,8):b.test(ALPH[:k],'trial',9)
    assert clean('أَبْجَدْ ی ک ؤ ئ')=='ابجديكوي'


def pen_cases(collection,out):
    src=read(out/'pen.csv')
    wanted={(z['pin'],int(z['p']),int(z['at'])):z for z in src if int(z['n'])>=19}
    sel={k[:2]for k in wanted}
    found={}
    vocab=pen.known(collection)
    for h,p,w in pen.texts(collection):
        if (h,p)not in sel:continue
        for a,b,rows in pen.maximal(w,vocab):
            if (h,p,a+1)not in wanted:continue
            q=wanted[h,p,a+1]
            x=''.join(z[0]for i,j,z,m in rows)
            assert digest(x)==q['digest']
            y=clean(x)
            assert len(y)==len(x)
            found[h,p,a+1]=y
    assert set(found)==set(wanted)
    return [(f'{h}.{p}.{a}',found[h,p,a])for h,p,a in sorted(found)]


def boundary(n):return n-max(8,2*n//5)


def permute(s,seed):
    a=list(s);i=boundary(len(a));r=random.Random(seed)
    for l,u in ((0,i),(i,len(a))):
        for k in (l,l+1):
            b=a[k:u:2];r.shuffle(b);a[k:u:2]=b
            assert sorted(b)==sorted(s[k:u:2])
    return ''.join(a)


def controls(sources,training,lengths,k):
    # Distinct families across every control, including the repeated length 19.
    rand=random.Random(SEED)
    banned=set()
    for a,n in enumerate(lengths,1):
        for lang in LANG:
            local=[(h,pp)for h,l,pp in sources if l==lang and h not in banned]
            rand.shuffle(local);num=0
            for h,pp in local:
                chosen=next(((p,s)for p,s in pp if len(s)>=n),None)
                if not chosen:continue
                p,s=chosen;i=rand.randrange(len(s)-n+1);x=s[i:i+n]
                if x in training:continue
                banned.add(h);num+=1
                key=f'C{a}.{lang}.{h}.{p}.{i}'
                yield 'ordinary',key,lang,x
                yield 'shuffled',key,lang,permute(x,key)
                if num==k:break
            assert num==k


def books(raw):
    training={x:[]for x in LANG};control=[]
    for h,l,pp in samples(raw):
        if h.startswith('AB'):training[l].extend(s for p,s in pp)
        else:control.append((h,l,pp))
    return training,control


def score(model,arm,tag,lang,x,m,num=N):
    q=dict(arm=arm,tag=tag,source=lang,n=len(x),cut=boundary(len(x)),sha256=digest(x))
    for label,s in [('start',x[:q['cut']]),('last',x[q['cut']:]),('full',x)]:
        q.update({label+'_'+k:v for k,v in model.test(s,arm+':'+tag+':'+label,num).items()})
    q['head']=int(q['start_p']<=.05/m)
    q['pass_both']=int(q['head']and q['last_p']<=.01)
    return q


def brief(y):
    g=defaultdict(list)
    for z in y:g[z['arm'],z['n']].append(z)
    for (a,n),s in sorted(g.items()):
        print(a,n,len(s),*[sum(r[k]for r in s)for k in ['head','pass_both']],
              sum(z['full_p']<=.05/8 for z in s),flush=True)


def run(raw,collection,out,private):
    check()
    targets=pen_cases(collection,out)
    assert len(targets)==8
    train,bank=books(raw);model=Model(train)
    print('training',[(l,len(y),sum(map(len,y)))for l,y in train.items()],flush=True)
    real=list(controls(bank,'|'.join('|'.join(words)for words in train.values()),
                       [len(x)for k,x in targets],20))
    trials=[('initials',k,'BB',x)for k,x in targets]+real
    write(private/'unspaced-words.csv',[dict(kind=t,tag=k,text=x)for t,k,l,x in trials])
    data=[]
    for t,k,l,x in trials:
        z=score(model,t,k,l,x,len(targets));data.append(z)
        if t=='initials':print(k,z['n'],z['start_p'],z['last_p'],z['full_p'],flush=True)
        if len(data)%40==0:print(len(data),flush=True)
    write(out/'unspaced.csv',data)
    brief(data)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
