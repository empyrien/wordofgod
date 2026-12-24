"""Small-sample order checks and all 89 opportunities behind the doubtful readings."""
from positions import HERE,h,save,lex,load,train,edges,score,corpus
from paragraphs import METHODS,readzip,savezip
from reverse import rawbook,listnums,string,apply
from forward_cards import written
from witness import total,variant
from editions import forms,folded
from itertools import accumulate,permutations,chain
from functools import lru_cache
from collections import Counter
from pathlib import Path
from html import unescape
import re,sys

PARTS=("six","twelve","boundary")
SPOTS=(55,56)
URL={"BH00031":"138668289","BH00431":"138668778","BH00746":"138668794"}
PAR={"BH00031":16,"BH00431":9,"BH00746":13}

def gallery():
    return {i:a for i,a in enumerate((a for a in load(HERE/"space/band-results.csv")if a["kind"]=="bands"),1)}

def delta(p):
    return tuple(y-x for x,y in zip((0,*p),p))

@lru_cache(None)
def order(m,t,n):
    return sorted(range(n),key=lambda i:h(f"letter-bands-v1/{m}/{t}/{n}/{i}"))

@lru_cache(400000)
def change(p,m,t):
    if not t:return p
    perm=order(m,t,len(p))
    if m=="words":return tuple(p[i]for i in perm)
    dx=delta(p)
    if m=="fixed":
        free=iter(i for i in perm if i and dx[i]!=1)
        perm=[i if not i or dx[i]==1 else next(free)for i in range(len(p))]
    steps=tuple(accumulate(dx[i]for i in perm))
    assert steps[-1]==p[-1]
    return steps

def variants(rows):
    for ix,a in rows.items():
        p=listnums(a["positions"]);n=listnums(a["next_positions"])
        groups=[];frozen=[]
        for i in p[:6]:
            if not groups or groups[-1][-1]!=i-1:groups.append([])
            groups[-1].append(i)
        arms={}
        s=delta(p[:6])
        arms["steps"]={tuple(accumulate(x)) for x in permutations(s)}
        arms["fixed"]={seq for seq in arms["steps"] if seq[0]==p[0] and all((x==1)==(y==1) for x,y in zip(s,delta(seq)))}
        arms["words"]=set(permutations(p[:6]))
        arms["blocks"]={tuple(chain.from_iterable(a))for a in permutations(groups)}
        yield ix,arms

def score_all(src,out):
    out.mkdir()
    sites=gallery()
    codes,vs=lex(src)
    books={b.pin:b for b in corpus(src,vs,{a["target"]for a in sites.values()}.__contains__)}
    data=[]
    for ix,r in sites.items():
        b=books[r["target"]];j=int(r["paragraph"])-1
        a=b.ends[j-1]if j else 0
        first=b.words[a:b.ends[j]]
        nxt=b.words[b.ends[j]:b.ends[j+1]]
        data.append((ix,first,nxt,listnums(r["positions"]),listnums(r["next_positions"])))
    def outputs():
        cases=[("real",0)]+[(m,t)for m in METHODS for t in range(1,1000)]
        for m,t in cases:
            for ix,first,nxt,p,z in data:
                for tag,length in (("six",6),("twelve",12)):
                    idx=change(p[:length],m,t)
                    yield m,t,tag,ix,tuple(first[i-1]for i in idx)
                a=change(p,m,t)[-8:];b=change(z,m,t)[:6]
                yield m,t,"boundary",ix,tuple(first[i-1]for i in a)+tuple(nxt[j-1]for j in b)
    pairs=set()
    for *_,w in outputs():pairs.update(edges(w))
    exact=list(variants({ix:sites[ix]for ix in SPOTS}))
    words={}
    for ix,levels in exact:
        for name,idx in levels.items():
            first=data[ix-1][1]
            # Distinct orders of positions, with the same words deduplicated in the word control.
            w=[tuple(first[i-1]for i in p)for p in sorted(idx)]
            if name=="words":w=list(dict.fromkeys(w))
            words[ix,name]=w
            for ex in w:pairs.update(edges(ex))
    print("Different joins",len(pairs),flush=True)
    link=lru_cache(None)(train(src,codes,vs,pairs))
    actual={};top={}
    for m,t,part,ix,w in outputs():
        val=score(w,link)
        if not t:actual[part,ix]=val
        key=m,t,part
        if key not in top or top[key][0]<val:top[key]=(val,ix)
    savezip(out/"maxima.csv.gz",[dict(m=m,trial=t,part=part,score=s,site=k)for (m,t,part),(s,k) in top.items()])
    save(out/"scores.csv",[dict(site=ix,**{part:actual[part,ix]for part in PARTS})for ix in sites])
    results=[];ranks=[]
    for tag in PARTS:
        for scope,idx in [("best",top["real",0,tag][1]),("Nush",55),("Ibna",56)]:
            orig=actual[tag,idx]
            ranks.append(dict(part=tag,scope=scope,site=idx,score=orig,rank=1+sum(actual[tag,i]>orig for i in sites),
                   equal=sum(actual[tag,i]==orig for i in sites),**{m:1+sum(top[m,t,tag][0]>=orig for t in range(1,1000))for m in METHODS}))
    save(out/"ranks.csv",ranks)
    for (ix,name),seqs in words.items():
        s=[score(w,link)for w in seqs];a=actual["six",ix]
        assert a in s
        results.append(dict(site=ix,order=name,actual=a,as_high=sum(u>=a for u in s),ties=s.count(a),orders=len(s),best=max(s)))
    save(out/"orders.csv",results)
    print("Scored",len(actual),len(top),flush=True)

def common(a,b):
    """Longest common subsequence of folded words, with no editing of either input."""
    d=[0]*(1+len(b))
    for x in a:
        old=d;d=[0]
        for i,y in enumerate(b):
            d.append(old[i]+1 if x==y else max(old[i+1],d[-1]))
    return d[-1]

def online(folder,k):
    s=(folder/(k.lower()+".html")).read_text(encoding="utf8")
    for row in re.findall(r"<p(?:\s[^>]*)?>(.*?)</p>",s,re.S):
        matches=re.findall(r'class="brl-location" id="([0-9]+)"',row)
        if not matches:continue
        assert len(matches)==1
        yield matches[0],forms(unescape(re.sub("<[^>]*>","",row)).strip())

def series(src):
    for k,_,ends,w,values in rawbook(src):
        if k=="BB00005":
            for name,words in variant(k,ends,w):
                yield "alphabet",name,88811,[total(t)for t in words[88810:]]
        if k=="BB00381":
            ws=dict(variant(k,ends,w))["bands"]
            assert ends[6]==314 and string(ws[314:321])=="ب س م ا ل ل ه"
            for x in [315,318,319]:
                yield "bands",("begin","alif","lam")[{315:0,318:1,319:2}[x]],x,[total(t)for t in ws[x-1:]]

def written_cases(src,html):
    from fractions import Fraction
    inv={k:{}for k in PAR};data={}
    for row in (src/"forms.tsv").open(encoding="utf8"):
        k=row.partition("\t")[0]
        if k in PAR:
            _,j,*w=row.rstrip("\n").split("\t")
            inv[k][int(j)]=w
    for k,para in PAR.items():
        seq=inv[k][para]
        yield k,"inventory",[(str(j),inv[k][j])for j in (para,para+1)if j in inv[k]],len(seq),2*len(seq),1
        refs=list(online(html,k))
        vals=[(common(folded(seq),folded(w)),len(seq)+len(w))for _,w in refs]
        quality=[Fraction(2*x,y)for x,y in vals]
        i=quality.index(max(quality))
        yield k,"reference",refs[i:i+2],*vals[i],quality.count(quality[i])

def witnesses(src,html,out,display=False):
    out.mkdir()
    routes=[];locations=[]
    steps=list(series(src))
    for k,edition,book,lcs,den,ties in written_cases(src,html):
        anchor,words=book[0]
        locations.append(dict(target=k,edition=edition,anchor=anchor,words=len(words),
                        digest=h(string(words)),common=lcs,total=den,ties=ties))
        for group,form,start,v in steps:
            if (k=="BH00746")!=(group=="alphabet"):continue
            cut=0
            for j,(loc,body)in enumerate(book):
                first=cut
                idx,cut,why=apply(v,first,len(body),"sum")
                text=string(body[t-1]for t in idx)
                if display:print(k,edition,form,j+1,len(idx),text)
                routes.append(dict(target=k,edition=edition,source=group,spacing=form,part=j+1,
                              anchor=loc,size=len(body),start=start+first,consumed=cut-first,
                              steps=string(v[first:first+len(idx)]),positions=string(idx),stop=why,digest=h(text)))
    save(out/"editions.csv",locations)
    save(out/"sites.csv",routes)

if __name__=="__main__":
    fn={"scores":score_all,"witness":witnesses,"show":lambda *a:witnesses(*a,display=True)}
    fn[sys.argv[1]](*map(Path,sys.argv[2:]))
