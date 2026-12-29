"""Check quotation placement without transcribing or publishing the sources.
python3 -B centenary.py RAW PREP OLDER_TSV OUT SHOGHI_7_HTML [QURAN_JSON]
https://www.bahai.org/fa/library/authoritative-texts/shoghi-effendi/letters-shoghi-effendi/7
"""
from bisect import bisect_left,bisect_right
from itertools import accumulate
from random import Random
from hashlib import sha256
from collections import defaultdict
from short_promise import all_books,fold,write,re,Path,sys

OMIT={'BH00005','BH00004','BH00008','BH00006','BH11432'}


def keys(source):
    pg=source.read_text().split('id="623368792"></a>')[1].split('</p>')[0]
    parts=re.findall('"([^"]+)"',pg)
    assert len(parts)==8
    return [fold(t).replace('ة','ه') for t in parts]


class Quote:
    def __init__(self,q):
        n=self.n=len(q)
        self.q=q
        k=self.k=min(8,n*15//100)
        self.mask={}
        for i,c in enumerate(q):self.mask[c]=self.mask.get(c,0)|(1<<i)
        self.seeds=[(i*n//(k+1),q[i*n//(k+1):(i+1)*n//(k+1)]) for i in range(k+1)]

    def costs(self,s):
        """Distance to successive prefixes, forcing the same left boundary."""
        n=self.n
        high=1<<(n-1)
        inc=-1;dec=0;cost=n
        for c in s:
            eq=self.mask.get(c,0)
            x=eq|dec
            d=(((eq&inc)+inc)^inc)|eq
            plus=dec|~(d|inc)
            minus=inc&d
            if plus&high:cost+=1
            if minus&high:cost-=1
            plus=1|(plus<<1)
            minus<<=1
            inc=minus|~(x|plus)
            dec=plus&x
            yield cost

    def candidates(self,s,edges):
        # At most k edits leave one of k+1 nonoverlapping pieces intact.
        # Its start can be displaced by at most k.
        n,k=self.n,self.k
        b=set()
        for off,t in self.seeds:
            j=s.find(t)
            while j!=-1:
                a=j-off
                lo=bisect_left(edges,a-k)
                hi=bisect_right(edges,min(a+k,len(s)-n+k))
                b.update(edges[lo:hi])
                j=s.find(t,j+1)
        return sorted(b)

    def match(self,s,edges):
        n,k=self.n,self.k
        for a in self.candidates(s,edges):
            sub=s[a:a+n+k]
            best=(k+1,None)
            for i,val in enumerate(self.costs(sub),1):
                if i>=n-k and val<best[0]:best=(val,i)
            if best[0]<=k:yield a,a+best[1],best[0]
        # Exact occurrences even inside a written conjunction count separately.
        i=s.find(self.q)
        while i!=-1:
            if edges[bisect_right(edges,i)-1]!=i:yield i,i+n,0
            i=s.find(self.q,i+1)


def trial():
    rng=Random(1269)
    for t in range(120):
        n=rng.randrange(5,74)
        q=''.join(rng.choices('acdef',k=n))
        a=Quote(q)
        s=''.join(rng.choices('abcdef',k=30))+q+q[:n//2]+'e'+q[n//2:]
        y=list(range(n+1));v=[]
        for c in s:
            z=[y[0]+1]
            for j,d in enumerate(q):
                z.append(min(y[j+1]+1,z[-1]+1,y[j]+int(c!=d)))
            v.append(z[-1]);y=z
        assert v==list(a.costs(s))
        for _ in range(a.k):
            x=rng.randrange(30,len(s))
            s=s[:x]+rng.choice(['','ff','a'])+s[x+1:]
        edges=list(range(0,len(s),3))+[len(s)]
        got={x:(y,e) for x,y,e in a.match(s,edges)}
        for pos in edges[:-1]:
            z=min((v,pos+i) for i,v in enumerate(a.costs(s[pos:pos+n+a.k]),1))
            assert got.get(pos)==((z[1],z[0]) if z[0]<=a.k else None),(t,q,s,pos,got.get(pos),z)
    print('tested 120 queries and all their candidate starts')


def best_run(evs,sign,limit):
    """One occurrence of each number. Never reuse a letter of a prior match."""
    best=(0,0,(),())
    evs=sorted(evs)
    for i,(a,b,k,w) in enumerate(evs):
        chain=[(1,(k,),(w,))]
        for j in range(i+1,len(evs)):
            l,r,m,v=evs[j]
            if limit and v-w>limit:break
            z=max([t for u,t in enumerate(chain,i)
                   if t[0] and evs[u][1]<=l and sign*(m-evs[u][2])>0],
                  default=(0,(),()))
            chain.append((z[0]+1,z[1]+(m,),z[2]+(v,)) if z[0] else z)
        best=max(best,max((ll,w-pp[-1],kk,pp) for ll,kk,pp in chain if ll))
    return best


def study(raw,prep,older,out,src,quran=Path('.work/quran.json')):
    qq=[Quote(q) for q in keys(src)]
    data=defaultdict(list)
    for k,q in enumerate(qq,1):
        data['keys'].append(dict(key=k,letters=q.n,limit=q.k,sha256=sha256(q.q.encode()).hexdigest()))
    for meta,w,ref in all_books(raw,prep,older,quran):
        s=''.join(w).replace('ة','ه')
        edges=list(accumulate(map(len,w),initial=0))
        pos=lambda i:bisect_right(edges,i)-1
        info={k:meta[k] for k in ['work','author','family']}
        info['eligible']=int(info['work'] not in OMIT)
        items=[]
        for k,q in enumerate(qq,1):
            # Representatives of overlapping alternative windows.
            retained=[]
            for x,y,e in sorted(q.match(s,edges),key=lambda a:(a[2],a[0],a[1])):
                if any(x<r and l<y for l,r in retained):continue
                retained.append((x,y))
                i=pos(x)
                data['found'].append(dict(**info,key=k,edits=e,start=i+1,offset=x-edges[i],
                    final=pos(y-1)+1,from_ref=ref(i),to_ref=ref(pos(y-1)),letters=y-x))
                items.append((x,y,k,i+1))
        if items:
            for group in ('all','last6'):
                sub=[t for t in items if group=='all' or t[2]>=3]
                if not sub:continue
                for d in (1,-1):
                    for limit in (600,0):
                        n,span,kk,pp=best_run(sub,d,limit)
                        data['order'].append(dict(**info,group=group,direction=d,limit=limit,n=n,
                           span=-span,keys=''.join(map(str,kk)),positions=' '.join(map(str,pp))))
        for m in re.finditer('قلهونب[اء]',s):
            i=pos(m.start())
            part=s[m.end():edges[min(i+25,len(w))]]
            found=re.search('بعلمه.*?احد.*?لاتعلمون',part)
            if not found:continue
            data['tiding'].append(dict(**info,at=ref(i),word=i+1,
              last=ref(pos(m.end()+found.end()-1)),
              **{'k%d'%k:' '.join(str(p-i-1) for _,_,z,p in sorted(items) if k==z) for k in range(1,9)}))
    for k,v in data.items():
        write(out/('centenary-'+k+'.csv'),' '.join(v[0]),v)
        print(k,len(v))


if __name__=='__main__':
    trial()
    if len(sys.argv)>1:study(*map(Path,sys.argv[1:]))
