"""Read successors of exact whole-word 19. Only coordinates leave the private cache.
python3 -B stream.py RAW OUTPUT
python3 -B stream.py RAW --show BH00001
"""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import permutations
from math import comb,log2
from random import Random
from bisect import bisect_right
from functools import lru_cache
import csv,json,sys

HERE=Path(__file__).resolve().parent
M=10**6
ORDERS=list(permutations(range(6)))


def write(out,name,cols,rows):
    with (out/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(cols.split())
        w.writerows(rows)


def alphabet(raw):
    vals,forms=[-1],['']
    letters='ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
    ab={c:(i%9+1)*10**(i//9) for i,c in enumerate(letters)}
    ab.update({'ء':1,'ة':5,'پ':2,'چ':3,'ژ':7,'گ':20,'ؤ':6,'ئ':10,'\u0674':1})
    for line in (raw/'forms-index.tsv').open():
        n,v,t=line.strip().split('\t')
        assert int(n)==len(vals)
        try:vv=sum(ab[c] for c in t)
        except KeyError:vv=-1
        assert vv==int(v)
        vals.append(int(v))
        forms.append(t)
    assert len(forms)==171621 and vals[forms.index('واحد')]==19
    return vals,forms


def records(raw,prefixes):
    with (raw/'records.tsv').open() as f:
        for row in f:
            if row[:2] not in prefixes:continue
            h,family,language,split,n,*rest=row.split()
            vals=list(map(int,rest))
            n=int(n)
            assert vals[n]==len(vals)-n-1
            yield h,family,language,vals[:n],vals[n+1:]


def representatives(raw):
    winners={}
    for h,f,lang,b,w in records(raw,('BB','BH')):
        k=(h[:2],f)
        winners[k]=min(winners.get(k,(0,'~')),(-len(w),h))
    return {h for n,h in winners.values()}


def select(values,words):
    by=defaultdict(list)
    for j,w in enumerate(words[:-1],1):
        if 1<=values[w]<=361:by[values[w]].append(j)
    ix=by[19]
    n=len(ix)
    opts=[(len(li),abs(x-19),x) for x,li in by.items() if x!=19 and n<=len(li)<=2*n]
    other=min(opts)[-1] if opts else None
    return ix,other,by.get(other,[])[:n]


class Aid:
    def __init__(self,raw,k):
        self.n=0
        self.k=k
        self.unigrams=Counter()
        self.out=Counter()
        self.pair=Counter()
        for h,f,l,b,w in records(raw,('AB',)):
            self.n+=len(w)
            self.unigrams.update(w)
            self.out.update(w[:-1])
            self.pair.update(zip(w,w[1:]))
        assert self.n==2104133

    @lru_cache(maxsize=600000)
    def score(self,x,y):
        p=(self.unigrams[y]+1)/(self.n+self.k)
        log=log2((self.pair[x,y]+50*p)/(self.out[x]+50)/p)
        return round(M*max(-5,min(5,log)))

    def total(self,t):
        return sum(self.score(x,y) for x,y in zip(t,t[1:]))

    def shuffled(self,t):
        # Return numerator before dividing by n. An ordered pair contributes P=1/n.
        c=Counter(t)
        return sum(a*(b-int(x==y))*self.score(x,y) for x,a in c.items() for y,b in c.items())

    def best(self,t):
        assert len(t)==6
        matrix=[[self.score(x,y) for y in t] for x in t]
        val=-10**12
        opts=[]
        for p in ORDERS:
            a,b,c,d,e,f=p
            s=matrix[a][b]+matrix[b][c]+matrix[c][d]+matrix[d][e]+matrix[e][f]
            if s>val:val,opts=s,[p]
            elif s==val:opts.append(p)
        return val,opts

    def window(self,t):
        return max((self.total(t[i:i+6]),-i) for i in range(len(t)-11))


def sign(q):
    d=Counter((j>0)-(j<0) for j in q)
    n=d[1]+d[-1]
    p=None if n<10 else sum(comb(n,k) for k in range(d[1],n+1))/2**n
    return dict(wins=d[1],ties=d[0],losses=d[-1],p=p)


def words(raw,need):
    out=defaultdict(list)
    for line in (raw/'forms.tsv').open():
        if line.partition('\t')[0] in need:
            h,p,*ws=line.split()
            out[h].extend((int(p),i,x) for i,x in enumerate(ws,1))
    return out


def show(raw,h):
    vals,_=alphabet(raw)
    forms=words(raw,{h})[h]
    _,_,_,b,w=next(x for x in records(raw,('BH','BB')) if x[0]==h)
    assert len(forms)==len(w)
    at,_,_=select(vals,w)
    for j in at:
        print(j, *forms[j-1], '→', j+1, *forms[j])
    print(' '.join(forms[j][2] for j in at))
    for a in range(0,len(at),6):print(a+1,' '.join(forms[j][2] for j in at[a:a+6]))


def samples(h,w,at,alt):
    n=len(at)
    pos={'actual':at,'shuffle':at[:],'ordinary':list(range(at[0],at[0]+n))}
    Random('word19-window-'+h).shuffle(pos['shuffle'])
    if alt:pos['alternative']=alt
    return pos


def compare(raw,out):
    v,forms=alphabet(raw)
    families=representatives(raw)
    model=Aid(raw,len(v)-1)
    for toy in ([1,1,2,2,3,4],[1,2,3,4,5,6]):
        vals=[model.total(perm) for perm in permutations(toy)]
        high,opts=model.best(toy)
        assert max(vals)==high and vals.count(high)==len(opts)
        assert sum(vals)*len(toy)==model.shuffled(toy)*720
    assert select([0,19,20,5],[1,1,3,2,3,2,1])==([1,2],20,[4,6])
    counts=defaultdict(Counter)
    signs=defaultdict(lambda:defaultdict(list))
    census=[]
    readings=[]
    searches=[]
    baskets=[]
    triggers=defaultdict(Counter)
    for h,f,l,b,w in records(raw,('BB','BH')):
        a=h[:2]
        at,x,alt=select(v,w)
        n=len(at)
        last=int(bool(w) and v[w[-1]]==19)
        p=lambda j:bisect_right(b,j)
        changed=sum(p(i-1)!=p(i) for i in at)
        primary=h in families
        for suffix in (['all','primary'] if primary else ['all']):
            label=a+'_'+suffix
            counts[label].update(dict(records=1,tokens=len(w),selected=n,end=last,nonempty=int(n>0),
                         at_least6=int(n>=6),at_least12=int(n>=12),cross=changed,
                         repeated=n-len({w[j] for j in at}),adjacent=sum(y==z+1 for z,y in zip(at,at[1:])),
                         matched6=int(n>=6 and x is not None),matched12=int(n>=12 and x is not None)))
            triggers[label].update(w[j-1] for j in at)
        if last or n:
            census.append([h,f,l,int(primary),len(w),n,last,changed,x or '',' '.join(str(j+1) for j in at)])
        if not primary or n<6:continue
        signs[a]['ordered_shuffle'].append(n*model.total([w[j] for j in at])-model.shuffled([w[j] for j in at]))
        totals,bests={},{}
        for name,pos in samples(h,w,at,alt).items():
            t=[w[j] for j in pos]
            z=model.total(t)
            totals[name]=z
            cost=model.shuffled(t)
            readings.append([h,name,n,z,cost])
            if name!='shuffle':
                for k in [0,6]:
                    if n<k+6:continue
                    u=t[k:k+6]
                    high,opts=model.best(u)
                    bests[name,k]=high
                    distinct=len({tuple(u[j] for j in q) for q in opts})
                    baskets.append([h,name,k+1,model.total(u),high,len(opts),distinct,
                                    ''.join(str(j+1) for j in opts[0]),int(tuple(range(6)) in opts)])
            if n>=12:
                z,j=model.window(t)
                searches.append([h,name,n,-j+1,z,' '.join(str(i+1) for i in pos[-j:-j+6])])
        signs[a]['intact_shuffle'].append(totals['ordinary']-totals['shuffle'])
        if alt:
            signs[a]['ordered_alternative'].append(totals['actual']-totals['alternative'])
            signs[a]['best_alternative'].append(bests['actual',0]-bests['alternative',0])
            if n>=12:signs[a]['next_best_alternative'].append(bests['actual',6]-bests['alternative',6])
        for name,pred in [('same_paragraph',lambda i,j:p(i-1)==p(i)==p(j-1)==p(j)),
                          ('not_adjacent',lambda i,j:j>i+1)]:
            edges=[model.score(w[i],w[j]) for i,j in zip(at,at[1:]) if pred(i,j)]
            if edges:
                score=model.shuffled([w[j] for j in at])
                signs[a][name].append(sum(edges)*n*(n-1)-score*len(edges))
    out.mkdir()
    write(out,'triggers','panel form_id n',[[k,i,n] for k,c in sorted(triggers.items()) for i,n in sorted(c.items())])
    write(out,'coordinates','work family lang primary words selected final crossing alternate_value one_based_words',census)
    write(out,'scores','work kind n total shuffle_numerator',readings)
    write(out,'clouds','work kind first original best optima distinct permutation original_best',baskets)
    write(out,'windows','work kind n start score one_based_words',searches)
    data=dict(counts=counts,signs={a:{k:sign(q) for k,q in d.items()} for a,d in signs.items()})
    (out/'summary.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    print(json.dumps(data,sort_keys=True))


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    if sys.argv[2]=='--show':show(Path(sys.argv[1]),sys.argv[3])
    else:compare(Path(sys.argv[1]),Path(sys.argv[2]))
