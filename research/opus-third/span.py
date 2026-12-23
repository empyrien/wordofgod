"""Supplement to the frozen experiment. See span-plan.md.

Using the same input directories as the primary study, add a verified
prayer comparison folder and an empty destination. No arguments tests
candidate retrieval against invented cases and explicit enumeration.
"""
import argparse
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import re

import study as s
import packet

HERE=Path(__file__).resolve().parent
PRAYERS=HERE.parent/"order-clues"/"prayer-sources.json"
VIEWS=("keys","surface","other")
K=2


def distance(a,b):
    """Levenshtein distance capped at three. A changed letter is one edit."""
    if abs(len(a)-len(b))>K:
        return K+1
    while a and b and a[-1]==b[-1]:
        a,b=a[:-1],b[:-1]
    while a and b and a[0]==b[0]:
        a,b=a[1:],b[1:]
    if not a or not b:
        return min(K+1,len(a)+len(b))
    inf=K+1
    prev={j:j for j in range(min(len(b),K)+1)}
    for i,x in enumerate(a,1):
        now={0:i} if i<=K else {}
        for j in range(max(1,i-K),min(len(b),i+K)+1):
            now[j]=min(prev.get(j,inf)+1,now.get(j-1,inf)+1,prev.get(j-1,inf)+(x!=b[j-1]))
        if min(now.values())>K:
            return inf
        prev=now
    return min(inf,prev[len(b)])


def index(targets):
    # Three nonempty disjoint pieces. With <=2 edits at least one is exact.
    # A surviving piece can have shifted by no more than two letters.
    out=defaultdict(list)
    for name,q in targets.items():
        if len(q)<K+1:
            raise ValueError("target too short")
        for j in range(K+1):
            a,b=j*len(q)//(K+1),(j+1)*len(q)//(K+1)
            out[q[a:b]].append((name,q,a))
    return out


def candidates(indexed,joined,bounds):
    """All possible starts, ends and distances. Bounds are stop-exclusive offsets."""
    positions=None
    seen=set()
    for piece,items in indexed.items():
        p=joined.find(piece)
        while p>=0:
            if positions is None:
                positions={b:i for i,b in enumerate(bounds)}
                assert len(positions)==len(bounds)
            for name,q,lead in items:
                for lo in range(max(0,p-lead-K),p-lead+K+1):
                    if lo not in positions:
                        continue
                    for hi in range(lo+len(q)-K,lo+len(q)+K+1):
                        if hi not in positions or (name,lo,hi) in seen:
                            continue
                        seen.add((name,lo,hi))
                        if (d:=distance(q,joined[lo:hi]))<=K:
                            yield name,positions[lo],positions[hi],d
            p=joined.find(piece,p+1)


def plain(rows):
    return "".join(s.normalize(row[2]).replace(" ","") for row in rows)


def keys(c,i,j):
    if not (0<=i<j<=len(c.ids)) or not all(c.ids[i:j]):
        raise ValueError("crosses a gap")
    return [c.key(x) for x in range(i,j)]


def more(c,j):
    out=[]
    for h in range(j,min(len(c.ids),j+10)):
        if not c.ids[h]:
            break
        out.append(c.key(h))
    return out


def locate(c,requested):
    """Index only the required text positions. All are matching words."""
    by=defaultdict(set)
    for pin,n,i in requested:
        by[pin].add((n,i))
    pos={}
    for r,pin in enumerate(c.pins):
        if pin not in by:
            continue
        for j in range(c.starts[r],c.starts[r+1]):
            if c.ids[j] and (c.para[j],c.num[j]) in by[pin]:
                pos[(pin,c.para[j],c.num[j])]=j
    if len(pos)!=len(set(requested)):
        raise ValueError("missing position")
    return pos


def prepare(c,rows):
    req=[(x[k]["pin"],*at) for x in rows for k in ("left","right") for at in x[k]["overlap"]]
    pos=locate(c,req)
    targets={}
    for row in rows:
        name=row["id"]
        (i,j),(f,g)=[[pos[(row[k]["pin"],*at)] for at in row[k]["overlap"]]
                     for k in ("left","right")]
        assert j-i+1==g-f+1==row["overlap"]
        assert keys(c,i,j+1)==keys(c,f,g+1)
        assert keys(c,i-4,j+1)+keys(c,g+1,g+5)==row["words"]
        shown=s.plain_rows(c.written(i-4,j))+s.plain_rows(c.written(g+1,g+4))
        other=s.plain_rows(c.written(i-4,i-1))+s.plain_rows(c.written(f,g+4))
        if "shown" in row["left"]:
            l,m,r=packet.shown(row)
            assert [v for u in l[-4:]+m+r[:4] for v in u]==shown
            assert s.plain_rows(c.written(f,g))==row["right"]["overlap_written"]
        written=plain(shown)
        alt=plain(other)
        sources={row[k]["family"] for k in ("left","right")}
        support={v[1] for v in row["support"]}
        targets[name]={"kind":row["kind"],"keys":"".join(row["words"]),"surface":written,
                       "other":alt,"spelling_distance_capped3":distance(written,alt),
                       "right_end":c.place(g+4),"right_next":more(c,g+5),
                       "sources":sorted(sources),"support":sorted(support),
                       "omission":row["without"]}
    assert len(targets)==len(rows)
    return targets


def measures(target,following):
    original=target["right_next"]
    lead=0
    for a,b in zip(original,following):
        if a!=b:
            break
        lead+=1
    return {"next":following,"n":len(following),"right_n":len(original),
            "complete":len(original)==len(following)==10,"prefix":lead,
            "fixed":sum(a==b for a,b in zip(original,following))}


def role(group,fam,target):
    if group=="primary":
        if fam in target["sources"]:
            return "constituent"
        if fam==target["omission"]:
            return "omitted"
        if fam in target["support"]:
            return "supports overlap"
    return "outside recorded families"


def tables(folder):
    manifest=s.load_json(PRAYERS)
    assert len(manifest)==10
    for k,v in manifest.items():
        data=(folder/v["url"].split("/")[-1]).read_bytes()
        assert sha256(data).hexdigest()==v["sha256"]
        raw=data.decode("utf8").split("#META#Header#End#",1)[1]
        # As in points-and-direction/sources.py but leave omissions and
        # original spellings intact until the primary tokenizer sees them.
        yield k,k,list(enumerate(re.split(r"(?m)^#+",raw),1))


@lru_cache(maxsize=190000)
def cached(chunk):
    return tuple(s.spell(chunk))


def segments(paragraphs):
    seg=[]
    for n,text in paragraphs:
        number=0
        for j,part in enumerate(s.OMISSION.split(text)):
            if j and seg:
                yield seg
                seg=[]
            for chunk in part.split():
                for word in cached(chunk):
                    number+=1
                    if word.normal==s.END:
                        if seg:
                            yield seg
                            seg=[]
                    else:
                        seg.append((n,number,word.normal,word.key))
    if seg:
        yield seg


def gather(a,column,patterns):
    keep=[j for j,r in enumerate(a) if r[column]]
    if not keep:
        return
    bits=[a[j][column] for j in keep]
    joined="".join(bits)
    bounds=[0]
    for x in bits:
        bounds.append(bounds[-1]+len(x))
    for (name,view),i,j,d in candidates(patterns,joined,bounds):
        first,last=keep[i],keep[j-1]
        following=[]
        for p in range(last+1,len(a)):
            if a[p][3]:
                following.append(a[p][3])
                if len(following)==10:
                    break
        yield name,view,d,list(a[first][:2]),list(a[last][:2]),bits[i:j],following


def exact_and_near(group,c,targets,rows):
    patterns={i:index({(k,v):t[v] for k,t in targets.items() for v in views})
              for i,views in ((2,("surface","other")),(3,("keys",)))}
    natural={r["id"]:r["words"] for r in rows}
    all_hits=[]
    for rec,(pin,fam,paras) in enumerate(zip(c.pins,c.labels,c.texts)):
        count=0
        for a in segments(paras):
            count+=sum(bool(r[3]) for r in a)
            for col in patterns:
                for k,v,d,start,end,parts,following in gather(a,col,patterns[col]):
                    t=targets[k]
                    all_hits.append({"id":k,"kind":t["kind"],"view":v,"d":d,"pin":pin,
                                     "family":fam,"role":role(group,fam,t),"from":start,"to":end,
                                     "words":parts,"original_exact":v=="keys" and parts==natural[k],
                                     **measures(t,following)})
        assert count==sum(1 for x in c.ids[c.starts[rec]:c.starts[rec+1]] if x)
    cached.cache_clear()
    return all_hits


def looser(group,c,targets,rows,hits):
    out=[]
    found=s.look(c,rows)
    positions=locate(c,[(place["pin"],*place["to"]) for row in found for place in row["texts"]])
    direct=set()
    for row,scan in zip(rows,found):
        name=row["id"]
        t=targets[name]
        assert name==scan["id"]
        if group=="primary":
            assert {(r[0],tuple(r[2]),tuple(r[3])) for r in row["loose"]}=={
                (p["pin"],tuple(p["from"]),tuple(p["to"])) for p in scan["texts"]}
        for p in scan["texts"]:
            for a,b in p["exact"]:
                direct.add((name,p["pin"],tuple(a),tuple(b)))
            end=positions[(p["pin"],*p["to"])]
            agreed=end>=3 and all(c.ids[end-3:end+1]) and keys(c,end-3,end+1)==row["words"][-4:]
            place={k:p[k] for k in ("pin","family","from","to","in_order","unbroken","exact")}
            out.append({"id":name,"kind":t["kind"],**place,"role":role(group,p["family"],t),
                        "last_four_exact":agreed,**(measures(t,more(c,end+1)) if agreed else {})})
    assert direct=={(r["id"],r["pin"],tuple(r["from"]),tuple(r["to"])) for r in hits if r["original_exact"]}
    return out


def trial():
    # Against the unoptimized distance on every substring of small strings.
    def reference(x,y):
        dp=list(range(len(y)+1))
        for i,v in enumerate(x,1):
            following=[i]
            for j,w in enumerate(y,1):
                following.append(min(dp[j]+1,following[-1]+1,dp[j-1]+(w!=v)))
            dp=following
        return dp[-1]
    samples=["".join(v) for j in range(7) for v in product("ات",repeat=j)]
    chosen={x:x for x in samples if len(x)>=3}
    lookup=index(chosen)
    for t in samples:
        for x in samples:
            assert distance(t,x)==min(3,reference(t,x))
        bounds=list(range(len(t)+1))
        expected={(key,i,j,d) for key in chosen for i in range(len(t)) for j in range(i+1,len(t)+1)
                  if (d:=reference(key,t[i:j]))<=2}
        assert expected==set(candidates(lookup,t,bounds))
    tests=[(1,"قل له صبر من اهل ... قل له"),(2,"صبرمن اهل و قول و كتبه انتهى قل له"),
           (3,"صبر من اهل كلمة")]
    a=list(segments(tests))
    assert len(a)==3
    k="قللهصبرمناهل"
    h=[r for v in a for r in gather(v,3,index({("x","keys"):k})) if r[2]==0]
    assert [line[3] for line in h]==[[1,1],[1,6],[2,8]],h
    assert [x[-1] for x in h]==[[],["قول","كتبه"],["كلمه"]]
    b=list(segments([(1,"قل له ... صبر من اهل")]))
    assert not [r for v in b for r in gather(v,3,index({("x","keys"):k}))]
    varied="قللهصبرمناهل"
    for txt in ("فللهصبرمناهل","قللهصبرمناهلل","قللهصبرمناه","فللهصبرمناه"):
        spans=[r for r in candidates(index({"x":varied}),txt,[0,len(txt)])]
        assert len(spans)==1 and spans[0][-1]==reference(txt,varied)
    assert not list(candidates(index({"x":varied}),"مخالف"+varied,[0,len(varied)+5]))
    short={"right_next":["قل","من"]}
    assert measures(short,["قل","شيء"])["prefix"]==1
    assert not measures(short,["قل","من"])["complete"]
    long={"right_next":list("abcdefghij")}
    v=measures(long,list("abdcefghij"))
    assert (v["prefix"],v["fixed"],v["complete"])==(2,8,True)
    targets={"x":{"keys":varied,"surface":varied,"other":varied,
                  "right_next":["قل"],"kind":"new","support":[],"sources":["u"],"omission":None}}
    corpus=s.Corpus([(pin,pin,[(1,"قل له صبر من اهل قل")]) for pin in ("u","w")])
    got=exact_and_near("primary",corpus,targets,[{"id":"x","words":"قل له صبر من اهل".split()}])
    assert {r["role"] for r in got}=={"constituent","outside recorded families"}
    assert sum(r["original_exact"] and r["prefix"]==1 for r in got)==2


def process(group,c,targets,rows,root):
    hits=exact_and_near(group,c,targets,rows)
    existing=looser(group,c,targets,rows,hits)
    stats={"records":len(c.pins),"matching_words":sum(bool(x) for x in c.ids),
           "families":len(set(c.labels)),"loose":len(existing),"found":len(hits),
           "exact":sum(r["original_exact"] for r in hits)}
    print(group,stats,flush=True)
    s.save_json(root/(group+".json"),{"counts":stats,"loose":existing,"hits":hits})
    return stats


def run(collection,series,quran,prayers,out):
    s.guard(series)
    out.mkdir(exist_ok=False,parents=False)
    base=series/"k7"
    outside=s.load_json(base/"outside.json")
    rows=list(s.frozen_rows(base,"full"))
    assert Counter(r["kind"] for r in rows)=={"known":1,"new":7,"false":3,"held":13}
    # The same string is a held case in the full build and a known
    # control with a family omitted. Its SHA-256 is necessarily identical.
    # Keep both roles, never treat them as two independent witnesses.
    rows=[dict(r,id=r["kind"]+"/"+r["id"]) for r in rows]
    assert len({r["id"] for r in rows})==len(rows)
    c=s.collection(collection)
    targets=prepare(c,rows)
    s.save_json(out/"targets.json",targets)
    totals={"primary":process("primary",c,targets,rows,out)}
    del c
    names={"Abdu'l-Baha":"ab","first lines":"incipits","Qur'an":"quran"}
    for k,c in s.outside_texts(collection,quran):
        assert len(c.pins)==outside[k]["texts"]
        totals[names[k]]=process(names[k],c,targets,rows,out)
        del c
    totals["prayers"]=process("prayers",s.Corpus(tables(prayers)),targets,rows,out)
    totals["inputs"]={f.name:sha256(f.read_bytes()).hexdigest() for f in [
        PRAYERS,HERE/"span.py",HERE/"span-plan.md",quran,base/"outside.json",base/"full.jsonl.gz"]}
    s.save_json(out/"summary.json",totals)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths",nargs="*",type=Path,help="COLLECTION SERIES QURAN PRAYERS OUT")
    a=parser.parse_args()
    if a.paths and len(a.paths)!=5:
        parser.error("supply five paths or none")
    trial()
    if a.paths:
        run(*a.paths)
