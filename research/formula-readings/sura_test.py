"""Test a 114-count position sequence on 39 manuscript lists.
python3 -B sura_test.py RAW QURAN OUT
"""
import gzip,json,random,sys
from collections import defaultdict,Counter
import numpy as np
from measure import primary,write,R,Path
sys.path.insert(0,str(R/'ordered-followers'))
from audit import inputs,t
import sura_counts as key

N=999


def material(raw):
    names,books,train,_=inputs(raw,False)
    ref=json.load(gzip.open(R/'tablet-order/sequence/sequence-positions.json.gz'))['books']
    seen=set();vol=[];stats=Counter()
    for name,row in zip(names,books,strict=True):
        entries=[]
        k=0
        last=None
        for (page,_,_),pin in ref[name]:
            jump=last is not None and page-last>4
            last=page
            if jump:
                assert row[k] is None
                k+=1
            item=row[k];k+=1
            lang=None;words=[]
            if item:
                assert pin==item[0]
                w=[t.fold(x) for p,a in item[3] for x in a if x]
                z=t.shingles(w)
                if w and not t.dup(z,seen):words=w;lang=item[2]
                else:stats['near']+=1
                seen.update(z)
            entries.append((pin,page,jump,lang,words))
        assert k==len(row)
        vol.append((name,entries[:114]))
    teach=defaultdict(list);plants=defaultdict(list)
    for h,f,l,ps in train:
        for pn,w in ps:
            q=[t.fold(x)for x in w if x]
            if len(q)<2 or t.dup(t.shingles(q),seen):continue
            (teach if h.startswith('BH') else plants)[l].append(q)
    assert set(teach)==set(plants)=={'ar','fa'}
    print('Material',stats,'trainer',[(l,len(teach[l]),len(plants[l]))for l in sorted(teach)],flush=True)
    return vol,{l:t.LM(q) for l,q in teach.items()},plants


class Design:
    def __init__(self,vol,seq,seed,arm):
        self.arm=arm
        self.where=[];self.edges=[];self.run=[];self.intervals=[];self.slot={}
        rng=random.Random(seed)
        for name,book in vol:
            texts=[z[-1] for z in book]
            pos=key.select(texts,seq)
            draws=[pos]+[key.control(texts,pos,rng,8)for i in range(N)]
            before=None
            for i,(pin,page,gap,lang,w)in enumerate(book):
                p=pos[i]
                current=len(self.where)
                self.where.append(dict(arm=arm,volume=name,ordinal=i+1,page=page,
                    work=pin or '',lang=lang or '',length=len(w),address=seq[i],
                    chosen=p or '',link=0))
                if p is None:before=None;continue
                sample=np.array([u[i]for u in draws],np.int32)
                slots,inverse=np.unique(sample,return_inverse=True)
                self.slot[current]=(p,[w[k-1]for k in slots],
                    int(inverse[0]),inverse.astype(np.int32))
                if not gap and before is not None and lang==book[i-1][3]:
                    self.edges.append((name,lang,before,current))
                    self.where[-1]['link']=1
                    self.run[-1].append(current)
                else:self.run.append([current])
                before=current
        self.by=defaultdict(list)
        for i in self.slot:
            row=self.where[i]
            self.by[row['volume'],row['lang']].append(i)
        self.odd=np.array([int(name[4:])%2==1 for name,_,_,_ in self.edges])
        self.ar=np.array([lang=='ar' for _,lang,_,_ in self.edges])
        self.indices=[]
        self.groups=[]
        at=0
        self.mobile=0
        for name,lang,i,j in self.edges:
            _,a,ai,left=self.slot[i]
            _,b,bi,right=self.slot[j]
            code=left*len(b)+right
            self.indices.append(at+code)
            # Only compare the combinations that actually occur.
            use=sorted(map(int,np.unique(code)))
            self.groups.append((lang,i,j,at,len(a)*len(b),[divmod(q,len(b)) for q in use]))
            at+=len(a)*len(b)
            self.mobile+=any(a[x]!=a[ai]or b[y]!=b[bi]for x,y in self.groups[-1][-1])
        self.width=at
        self.indices=np.asarray(self.indices)
        print(arm,'slots',len(self.slot),'edges',len(self.edges),'mobile',self.mobile,
              'longest',max(map(len,self.run)),flush=True)

    def scores(self,lm,replace=None,reverse=False):
        vals=np.zeros(self.width,float)
        update={} if replace is None else replace
        for lang,i,j,at,count,pairs in self.groups:
            _,a,ai,_=self.slot[i];_,b,bi,_=self.slot[j]
            ab=lm[lang]
            for x,y in pairs:
                u=update.get(i,a[x]) if x==ai else a[x]
                v=update.get(j,b[y]) if y==bi else b[y]
                vals[at+x*len(b)+y]=ab(v,u) if reverse else ab(u,v)
        return vals[self.indices]

    def report(self,m):
        parts=[]
        for label,k in [('all',np.ones(len(m),bool)),('odd',self.odd),('even',~self.odd),
                        ('ar',self.ar),('fa',~self.ar)]:
            scores=m[k].sum(axis=0)
            neutral=scores[1:]
            p=key.exact_p(scores[0],neutral+1e-10)
            parts.append(dict(arm=self.arm,subset=label,links=int(k.sum()),
                      score=round(float(scores[0]),7),null=round(float(neutral.mean()),7),
                      spread=round(float(neutral.std()),7),tail=round(float(p),5)))
        return parts


def gate(report):
    return int(all(r['tail']<=a for r,a in zip(report,[.01,.05,.05])))


def power(d,lm,plants):
    rng=random.Random(99085)
    source={}
    rows=[]
    for rep in range(50):
        full={}
        for r in d.run:
            l=d.where[r[0]]['lang']
            k=l,len(r)
            if k not in source:source[k]=[w for w in plants[l] if len(w)>=len(r)]
            q=rng.choice(source[k])
            start=rng.randrange(len(q)-len(r)+1)
            full.update(zip(r,q[start:start+len(r)],strict=True))
        weak={i:x for i,x in full.items()if rng.random()>=.5}
        broken={}
        for items in d.by.values():
            w=[full[i]for i in items]
            rng.shuffle(w);broken.update(zip(items,w,strict=True))
        for tag,insert in [('full',full),('half',weak),('scrambled',broken)]:
            test=d.report(d.scores(lm,insert))
            rows.append(dict(tag=tag,rep=rep+1,count=len(insert),all=test[0]['tail'],
                             odd=test[1]['tail'],even=test[2]['tail'],passed=gate(test)))
    return rows


def run(raw,qfile,out):
    key.self_test()
    assert [len(t['verses'])for t in json.load(qfile.open())]==key.KEY
    vol,model,donors=material(raw)
    pos=Design(vol,key.KEY,99083,'counts')
    wrong=Design(vol,key.DECOY,99084,'later')
    control=power(pos,model,donors)
    write(out/'sura-power.csv',control)
    print('Power',Counter(r['tag']for r in control if r['passed']),flush=True)
    cases=[];runs=[];summary=[];per=[]
    for d in (pos,wrong):
        cases.extend(d.where)
        for r in d.run:
            start=d.where[r[0]];end=d.where[r[-1]]
            runs.append(dict(arm=d.arm,volume=start['volume'],lang=start['lang'],
                      first=start['ordinal'],last=end['ordinal'],words=len(r)))
        f=d.scores(model);b=d.scores(model,reverse=True)
        count=len(d.slot);longest=max(map(len,d.run))
        for row,rev in zip(d.report(f),d.report(b)):
            row.update(slots=count,mobile=d.mobile,longest=longest,
                       reverse=rev['score'],reverse_p=rev['tail'])
            summary.append(row)
        for name,entries in vol:
            mask=np.array([w==name for w,*_ in d.edges])
            arr=f[mask].sum(axis=0)
            per.append(dict(arm=d.arm,volume=name,positions=len(entries),
                  used=sum(z['volume']==name and bool(z['chosen'])for z in d.where),
                  links=int(mask.sum()),score=round(arr[0],6),mean=round(arr[1:].mean(),6),
                  longest=max((s['words']for s in runs if s['arm']==d.arm and s['volume']==name),default=0)))
    write(out/'sura-positions.csv',cases)
    write(out/'sura-runs.csv',runs)
    write(out/'sura-summary.csv',summary)
    write(out/'sura-volumes.csv',per)
    print([(r['arm'],r['subset'],r['links'],r['tail'])for r in summary])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
