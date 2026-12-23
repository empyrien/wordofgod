"""Preregistered scan of six labels and all comparable runs of هو and قل.
Writes coordinates, no prayer text. See groups-method.md. Python 3.9 or later.
"""
from collections import Counter
from pathlib import Path
from functools import lru_cache
from bisect import bisect_right
import argparse,csv,json
from label_groups import NAMES,ATTR,clean
from ending import inclusion,attach,normalize

EXPOSED={"BB00483","BB00490","BB00500","BB00530"}
NAMED=set(NAMES)
DETACH={"اظهر","اوسع","و"}|NAMED|set(ATTR)
HO="هو"
CUE="قل ما شاء الله لا".split()
TAIL="الا لله رب السموات و رب الارض رب العالمين".split()


@lru_cache(maxsize=50000)
def separate(s):
    if s==HO or HO not in s:
        return (s,)
    a,b=s.split(HO,1)
    if (not a or a in DETACH) and (not b or b in DETACH):
        return tuple(x for x in (a,HO,b) if x)
    return (s,)


def flatten(pp,joined,changes):
    words=[]
    ends=[]
    for n,row in pp:
        assert n==len(ends)+1
        for w in row:
            if joined and HO in w:
                other=separate(w)
                if len(other)>1:
                    changes[(w," ".join(other))]+=1
                words.extend(other)
            else:
                words.append(w)
        ends.append(len(words))
    return words,ends


def locate(ends,i):
    p=bisect_right(ends,i)
    assert p<len(ends)
    return [p+1,i+1-(ends[p-1] if p else 0)]


def clusters(w,s,t):
    """All windows touching the six markers, scoring distinct and total names."""
    if t-s>=30:
        return 0,0
    width=min(30,len(w))
    best=total=0
    for z in range(max(0,t+1-width),min(s,len(w)-width)+1):
        v=[x for x in w[z:z+width] if x in NAMED]
        best=max(best,len(set(v)))
        total=max(total,len(v))
    return best,total


def profile(w,cuts,j,ends):
    pos=cuts[j:j+6]
    s=pos[0]
    k=pos[-1]
    assert k-s<30
    nxt=cuts[j+6] if len(cuts)>j+6 else len(w)
    gaps=[b-a for a,b in zip(pos,pos[1:]+[nxt])]
    attrs=[]
    names=[]
    for a,h in zip(pos,gaps):
        attrs.append(w[a+1] if h>=2 else "")
        names.append(w[a+2] if h>=3 else "")
    order="".join(str(NAMES.index(v)+1) if v in NAMED else "-" for v in names)
    paired=[v in NAMED and ATTR[NAMES.index(v)]==u for v,u in zip(names,attrs)]
    ds,n=clusters(w,s,k)
    which=0
    for loc in range(6):
        signature=[3]*6
        signature[loc]=4
        if gaps[:5]==signature[:5] and gaps[-1]>=signature[-1]:
            assert not which
            which=loc+1
    if n<4 and not which:
        return
    p,i=locate(ends,s)
    q,r=locate(ends,min(s+18,len(w)-1))
    tail=bisect_right(ends,k)
    visible=bool(which and (nxt==s+19 or s+19 in ends[tail:]))
    if which:
        assert sum(gaps[:5])==k-s and len(w)-s>=19
    return dict(paragraph=p,word=i,word_in_work=s+1,stop19_paragraph=q,stop19_word=r,
                distinct=ds,count_names=n,order=order,pair_matches=sum(paired),
                six_pairs=int(all(paired) and set(names)==NAMED),
                gaps=" ".join(map(str,gaps)),four=which,end_mark=int(visible),
                crosses=int(p!=q),broken_last=int(bool(which and ends[tail]<s+19)),
                distinct_thirds=len(set(names)-{""}),extra_at_start=w[s+3] if gaps[0]==4 and n>=4 else "")


def windows(w,ends):
    marks=[k for k,t in enumerate(w) if t==HO]
    for i in range(len(marks)-5):
        if marks[i+5]-marks[i]<30:
            d=profile(w,marks,i,ends)
            if d:
                yield d


def ranges(w,ends):
    begin=[i for i,t in enumerate(w) if t=="قل" and w[i:i+len(CUE)]==CUE]
    for i,s in enumerate(begin):
        nxt=begin[i+1] if i+1<len(begin) else len(w)
        p,j=locate(ends,s)
        p_end=ends[p-1]
        varied=w[s+5] if s+5<len(w) else ""
        body=w[s+6:min(nxt,s+15)]
        tail=0
        for mode,pattern in ((1,TAIL),(2,list(attach(TAIL)))):
            if body[:len(pattern)]==pattern:
                tail=mode
            alt=["السماوات" if v=="السموات" else v for v in pattern]
            if body[:len(pattern)]==alt:
                tail=mode+2
        h=6+len(TAIL)-int(tail in (2,4))
        prev=begin[i-1] if i else None
        last_here=min(nxt,p_end)
        yield dict(paragraph=p,word=j,word_in_work=s+1,term=varied,
                   tail=tail,distance=nxt-s if nxt!=len(w) else "",
                   stop=last_here-s,
                   short=int(body[:7]==TAIL[:-2] and last_here-s==13),
                   strict_next=int(tail!=0 and h==nxt-s and nxt!=len(w)),
                   loose_next=int(12<=nxt-s<=16 and nxt!=len(w)),
                   loose_prev=int(prev is not None and 12<=s-prev<=16))


def write_csv(folder,fn,rows,header):
    with (folder/(fn+".csv")).open("x",encoding="utf8",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=header.split(),lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)


def describe(rows):
    ans={}
    for pre in ("BB","BH"):
        for v in ("literal","detached"):
            for group in (0,1):
                items=[r for r in rows if r["pin"].startswith(pre) and r["form"]==v and r["exposed"]==group]
                d={}
                def total(key,subset):
                    d[key]=[len(subset),len({r["pin"] for r in subset}),len({r["family"] for r in subset})]
                total("labels",[r for r in items if r["distinct"]>=4])
                total("labels_with_repetitions",[r for r in items if r["count_names"]>=4])
                total("exact_pairs",[r for r in items if r["six_pairs"]])
                for k in range(1,7):
                    h=[r for r in items if r["four"]==k]
                    total(str(k)+"_prefix",h)
                    total(str(k)+"_closed",[r for r in h if r["end_mark"]])
                    total(str(k)+"_one_paragraph",[r for r in h if r["end_mark"] and not r["crosses"]])
                    total(str(k)+"_distinct",[r for r in h if r["end_mark"] and r["distinct_thirds"]==6])
                    total(str(k)+"_pairs",[r for r in h if r["end_mark"] and r["six_pairs"]])
                ans[pre+"-"+v+("-known" if group else "-others")]=d
    return ans


def survey(root,out,inspect=False):
    ledger=[]
    traces=[]
    tally={}
    transformations=[]
    catalog=inclusion.inv.catalog(root)
    for prefix in ("BB","BH"):
        stats=Counter()
        changes=Counter()
        stats["catalogued"]=sum(pin.startswith(prefix) for pin in catalog)
        for pin,family,pars in inclusion.readings(root,prefix):
            pp=[(n,clean(normalize(s)).split()) for n,s in pars]
            stats["loaded"]+=1
            if not any(s for _,s in pp):
                continue
            stats["with_text"]+=1
            stats["paragraphs"]+=len(pp)
            pre=dict(pin=pin,family=family,exposed=int(pin in EXPOSED))
            for form in ["literal","detached"]:
                w,ends=flatten(pp,form=="detached",changes)
                stats[form+"_words"]+=len(w)
                stats[form+"_pronoun"]+=w.count(HO)
                for row in windows(w,ends):
                    ledger.append(dict(pre,form=form,**row))
                    if inspect:
                        start=row['word_in_work']-1
                        print(pin,form,row['paragraph'],row['word'],row["four"],row["end_mark"]," ".join(w[start:start+21]))
            w,ends=flatten(pp,False,changes)
            for row in ranges(w,ends):
                traces.append(dict(pre,**row))
        tally[prefix]=dict(stats)
        transformations.extend(dict(author=prefix,token=k,split=z,n=v) for (k,z),v in sorted(changes.items()))
    write_csv(out,"group-windows",ledger,"pin family exposed form paragraph word word_in_work stop19_paragraph stop19_word distinct count_names order pair_matches six_pairs gaps four end_mark crosses broken_last distinct_thirds extra_at_start")
    write_csv(out,"group-openings",traces,"pin family exposed paragraph word word_in_work term tail distance stop short strict_next loose_next loose_prev")
    write_csv(out,"group-splits",transformations,"author token split n")
    info=dict(survey=tally,summary=describe(ledger))
    with (out/"group-counts.json").open("x",encoding="utf8") as f:
        json.dump(info,f,ensure_ascii=False,indent=1,sort_keys=True)
        f.write("\n")
    print(tally,len(ledger),len(traces),len(transformations))


def test():
    for i in range(6):
        v=" ".join("هو "+a+" "+b+(" اظهر" if j==i else "") for j,(a,b) in enumerate(zip(ATTR,NAMES))).split()
        q=list(windows(v,[19]))
        assert len(q)==1 and q[0]["four"]==i+1 and q[0]["end_mark"] and q[0]["six_pairs"]
        v.append("مزيد")
        assert not next(windows(v,[20]))["end_mark"]
        assert next(windows(v,[19,20]))["end_mark"]
    assert separate("اظهرهوحي")==("اظهر","هو","حي") and separate("اهوال")==("اهوال",)
    assert locate([0,4,4,11],4)==[4,1]
    clause=CUE+["علم"]+TAIL
    one=list(ranges(clause+clause,[30]))
    assert one[0]["strict_next"] and not one[1]["strict_next"]
    assert list(ranges(clause[:-2],[13]))[0]["short"]
    v=["هو"]*6+["الله"]*4
    assert list(windows(v,[10]))[0]["distinct"]==1


if __name__=="__main__":
    test()
    parser=argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("--inspect",action="store_true")
    opts=parser.parse_args()
    opts.out.mkdir(exist_ok=True,parents=True)
    survey(opts.root,opts.out,opts.inspect)
