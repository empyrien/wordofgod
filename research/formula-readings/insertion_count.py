"""Count opportunities before inspecting sequences or measuring order.
c++ -std=c++17 -O3 insertion_sites.cpp -o /tmp/insert-site
python3 -B insertion_count.py RAW /tmp/insert-site OUT
"""
import gzip,json,subprocess,math,sys
from collections import Counter,defaultdict
from functools import cache
from page_words import Path,read,write,letters
from insertion_roles import role


def archive():
    path=Path(__file__).resolve().parents[1]/'tablet-order/sequence/sequence-positions.json.gz'
    books=json.load(gzip.open(path))['books']
    first={}
    names=sorted(k for k in books if k.startswith('INBA'))
    assert len(names)==39
    for v,n in enumerate(names,1):
        for i,((p,_,_),h)in enumerate(books[n],1):
            if h:first.setdefault(h,dict(volume=n,page=p,entry=i,reserved=int(v%5==0)))
    return first


def corpus(raw,lang):
    cat={m['PIN']for m in read(raw/'catalog.csv')if m['PIN'].startswith('BH')and m['Language']==lang}
    fam={r['pin']:r['family']for r in read(raw/'records.csv')}
    skip={fam[h]for h in ('BH08436','BH02402')}
    ix=archive()
    work=defaultdict(list);ps=[];vocab={}
    norm=cache(letters)
    for s in (raw/'forms.tsv').open():
        if s[:7]not in cat:continue
        h,p,*w=s.split()
        if fam[h]in skip:continue
        words=tuple(vocab.setdefault(y,len(vocab))for u in w if(y:=norm(u)))
        if len(words)<4:continue
        ps.append((h,int(p),words))
    ps.sort()
    for i,(h,p,x)in enumerate(ps):work[h].append(i)
    return fam,ix,ps,work,tuple(vocab)


def scan(prog,ps,fam,ix):
    labels={}
    def encode(h,x):
        return ' '.join(map(str,[labels.setdefault(fam[h],len(labels)),int(h in ix),len(x),*x]))
    text=str(len(ps))+'\n'+'\n'.join(encode(h,w)for h,p,w in ps)+'\n'
    found=subprocess.run([str(prog.resolve())],input=text,text=True,capture_output=True,check=True)
    for line in found.stdout.splitlines():
        p,i,q,j,t,l,r=map(int,line.split())
        u=ps[p][2];v=ps[q][2]
        assert u[i-l:i]==v[j-l:j] and u[i:i+r]==v[t:t+r]
        assert min(l,r)>=3 and l+r>=9 and 4<=t-j<=60
        yield p,i,q,j,t,l,r


def census(raw,prog,lang):
    fam,ix,ps,work,vocab=corpus(raw,lang)
    roles=[role(lang,w)for w in vocab]

    @cache
    def companion(q,j,t):
        h,p,x=ps[q];a=roles[x[j]];b=roles[x[t-1]];n=t-j
        for u in work[h]:
            z,y,v=ps[u]
            for k in range(len(v)-n+1):
                if u==q and k<t and j<k+n:continue
                if roles[v[k]]!=a or roles[v[k+n-1]]!=b:continue
                if v[k:k+n]!=x[j:t]:return y,k
        return None

    total=Counter();options=defaultdict(list)
    for p,i,q,j,t,l,r in scan(prog,ps,fam,ix):
        a,ap,x=ps[p];b,bp,y=ps[q]
        assert fam[a]!=fam[b]
        for arm,h in [('short',a),('long',b)]:
            if h not in ix:continue
            total[arm]+=1
            where=companion(q,j,t)
            if not where:continue
            pos=(-l-r,-min(l,r),j-t,a,b,ap,bp,i,j)
            h1,k=where
            row=dict(lang=lang,order=arm,short=a,ps=ap,cut=i,long=b,pl=bp,word=j+1,n=t-j,
                     left=l,right=r,opening=roles[y[j]],closing=roles[y[t-1]],bin=(t-j).bit_length(),
                     other_p=h1,other_word=k+1,**ix[h])
            options[arm].append((pos,y[j:t],row))
    for arm in ('short','long'):
        seen=set();pieces=set();rows=[]
        for pos,x,d in sorted(options[arm]):
            z={fam[d['short']],fam[d['long']]}
            if seen&z or x in pieces:continue
            seen.update(z);pieces.add(x);rows.append(d)
        rows.sort(key=lambda d:(d['volume'],d['entry']))
        count=Counter(d['volume']for d in rows)
        for d in rows:d['linked']=int(count[d['volume']]>1)
        test=[d for d in rows if d['linked'] and not d['reserved']]
        rep=[d for d in rows if d['linked'] and d['reserved']]
        pairs=Counter(d['volume']for d in test)
        pools=Counter((d['opening'],d['closing'],d['bin'])for d in test)
        movable=sum(c for c in pools.values()if c>1)
        orders=math.prod(math.factorial(c)for c in pools.values())
        yield rows,dict(lang=lang,order=arm,paragraphs=len(ps),works=len(work),raw=total[arm],
              matched=len(options[arm]),retained=len(rows),single=sum(c==1 for c in count.values()),
              sites=len(test),seams=len(test)-len(pairs),volumes=len(pairs),movable=movable,
              arrangements=orders,swaps=2**len(test),reserve_sites=len(rep),
              reserve_volumes=len({r['volume']for r in rep}),
              eligible=int(len(test)>=7 and orders>=80 and len(rep)>=2))


def check(prog):
    # Flank extension, inclusive limits, same-family and missing-index exclusions.
    for n in (3,4,6,60,61):
        a=tuple(range(10));b=a[:4]+(11,)*n+a[4:]
        for same,listed in [(0,1),(1,1),(0,0)]:
            z=list(scan(prog,[('s',1,a),('t',1,b)],{'s':0,'t':1-same},{'t'}if listed else set()))
            assert z==([(0,4,1,4,4+n,4,6)]if 4<=n<=60 and listed and not same else [])


def run(raw,prog,out):
    check(prog)
    all_rows=[];counts=[]
    for lang in ('Ara','Per'):
        for rows,info in census(raw,prog,lang):
            print(info,flush=True);all_rows+=rows;counts.append(info)
    write(out/'insertion-sites.csv',all_rows)
    write(out/'insertion-counts.csv',counts)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
