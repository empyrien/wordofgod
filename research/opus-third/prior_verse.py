"""Prior-verse continuation check. See prior-verse-plan.md.
python3 -B prior_verse.py COLLECTION QURAN_JSON trial NEW
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from itertools import product
import sys
import json

from actions import inclusion
import both_sides as b
from check_context import sequences
import more_context as m
from order_check import load,encoded,put,digest
import study as s
import span

MODES=("literal","no_alif")


def fold(seq,mode):
    raw="".join(s.normalize(w).replace(" ","") for w in seq)
    return raw if mode=="literal" else raw.replace("ا","")


class Reference:
    """One chapter at a time. Offset maps from letters to printed words."""
    def __init__(self,chapters,mode):
        self.mode=mode
        self.blocks=[]
        self.prefix=defaultdict(list)
        for ch in chapters:
            words=[]
            for v in ch["verses"]:
                index=0
                for raw in v["text"].split():
                    norm=fold([raw],mode)
                    # In particular ignore isolated prosody symbols that have no letters.
                    if not fold([raw],"literal"):
                        continue
                    index+=1
                    if norm:
                        words.append((norm,v["id"],index,raw))
            if not words:
                continue
            starts={}
            ends={}
            text="".join(x[0] for x in words)
            j=0
            for ix,(word,*_) in enumerate(words):
                starts[j]=ix
                self.prefix[text[j:j+6]].append((len(self.blocks),j))
                j+=len(word)
                ends[j]=ix
            self.blocks.append((ch["id"],text,starts,ends,words))

    def entry(self,num,start,end):
        chapter,text,starts,ends,words=self.blocks[num]
        span_words=words[starts[start]:ends[end]+1]
        return dict(chapter=chapter,first=span_words[0][1:3],last=span_words[-1][1:3],
                    words=" ".join(w[-1] for w in span_words),key=text[start:end])

    def lookup(self,seq):
        query=fold(seq,self.mode)
        if not query:
            return []
        where=self.prefix.get(query[:6],[]) if len(query)>=6 else (
            (i,j) for i,(_,_,starts,_,_) in enumerate(self.blocks) for j in starts)
        result=[]
        for i,j in where:
            ch,text,starts,ends,_=self.blocks[i]
            if text.startswith(query,j) and j+len(query) in ends:
                result.append(self.entry(i,j,j+len(query)))
        return result

    def near(self,seq):
        """A single edit leaves at least one of two nonempty halves intact."""
        query=fold(seq,self.mode)
        mid=len(query)//2
        assert mid
        out=[]
        for i,(_,text,starts,ends,_) in enumerate(self.blocks):
            anchors=set()
            for part,offset in ((query[:mid],0),(query[mid:],mid)):
                p=text.find(part)
                while p!=-1:
                    for shift in (-1,0,1):
                        anchors.add(p-offset+shift)
                    p=text.find(part,p+1)
            for j in sorted(anchors & starts.keys()):
                for k in range(j+len(query)-1,j+len(query)+2):
                    if k in ends and span.distance(query,text[j:k])==1:
                        out.append(self.entry(i,j,k))
        return out


def core(left,mid,right):
    assert len(mid)==7 and len(left)>=2 and len(right)>=2
    return left[-2:]+mid+right[:2]


def junction(label,author,left,mid,right,source,near=False):
    hits={}
    close={}
    for i,j in product((0,1),repeat=2):
        q=core(left[i],mid,right[j])
        arm="AB"[i]+"XY"[j]
        h=source.lookup(q)
        if h:
            hits[arm]=h
        if near:
            dist=source.near(q)
            if dist:
                close[arm]=dist
    actual=bool(set(hits)&{"AX","BY"})
    swapped=bool(set(hits)&{"AY","BX"})
    result=("original" if actual and not swapped else "crossed" if swapped and not actual
            else "both" if actual else "neither")
    return dict(label=label,author=author,result=result,reference=hits,
                middle=source.lookup(mid),one_edit=close)


def blocked(trial):
    families,old,_=m.banned(trial)
    for row in load(trial/"far"/"window32.json").values():
        families.update(x["family"] for x in row["sources"])
        for seq in sequences(row):
            old.update(b.windows(seq,7))
    return families,old


def rank(mid):
    return sha256(("prior-verse-1/"+" ".join(mid)).encode()).hexdigest()


def tally(answers,field="result"):
    totals={}
    for code in ("BB","BH","all"):
        group=[v for v in answers.values() if code=="all" or v["author"]==code]
        t=Counter(x[field] for x in group)
        totals[code]=dict(counts=t,n=len(group),middle=sum(bool(r["middle"]) for r in group),
                          has_one_edit=sum(bool(r["one_edit"]) for r in group),
                          informative=t["original"]+t["crossed"],
                          p=m.sign(t["original"],t["crossed"]))
    return totals


def fresh(t,pool,ref):
    claimed=set()
    text=set()
    observed={}
    selected=[]
    for code,j,k in pool:
        mid=t.text(j,7)
        assert code==rank(mid)
        loc=(j,k)
        author=t.pins[t.record(j)][:2]
        left=[t.text(i-2,2) for i in loc]
        right=[t.text(i+7,2) for i in loc]
        ans=junction(code,author,left,mid,right,ref)
        ans["coords"]=[[t.pins[t.record(i)],t.families[t.record(i)],t.para[i],t.nums[i]] for i in loc]
        ans["arms"]=dict(left=left,mid=mid,right=right)
        observed[code]=ans
        if ans["result"] in ("neither","both"):
            ans["status"]="not informative"
            continue
        fam={t.families[t.record(i)] for i in loc}
        grams={x for p in loc for x in b.windows(t.text(p-32,71),7)}
        if fam&claimed:
            ans["status"]="family already used"
        elif grams&text:
            ans["status"]="overlapping phrase"
        else:
            claimed.update(fam)
            text.update(grams)
            ans["status"]="kept"
            selected.append(code)
    assert len(pool)==len(observed)
    keep=tally({k:observed[k] for k in selected})
    size=keep["all"]["n"]>=12 and min(keep[k]["n"] for k in ("BB","BH"))>=4
    passed=size and all(4*keep[k]["counts"]["original"]>=3*keep[k]["n"] for k in ("BB","BH"))
    return dict(all_candidates=tally(observed),kept=keep,enough=size,
                passed=passed and keep["all"]["p"]<=.01,
                records=list(observed.values()),ranking=selected)


def run(collection,quran,trial,dest):
    chapters=load(quran)
    assert len(chapters)==114 and sum(len(c["verses"]) for c in chapters)==6236
    past=load(trial/"far"/"window32.json")
    assert len(past)==64
    fam,used=blocked(trial)
    t=b.Tape()
    for pin,f,pars in sorted(inclusion.readings(collection),key=lambda z:z[0]):
        if f not in fam:
            t.append(pin,f,pars)
    b.shapes.cache_clear()
    counts=Counter()
    pool=sorted((rank(t.text(j,7)),j,k) for _,j,k in m.pool(t,used,counts))
    dest.mkdir(exist_ok=False)
    summary=dict(records=len(t.pins),banned=sorted(fam),old_strings=len(used),
                 quran=digest(quran.read_bytes()),counts=counts)
    print("Eligible:",len(pool),flush=True)
    for mode in MODES:
        ref=Reference(chapters,mode)
        baseline={}
        for label,r in past.items():
            a=r["shown"]
            baseline[label]=junction(label,r["author"],a["left"],a["middle"][0],
                                     a["right"],ref,mode=="literal")
        data=fresh(t,pool,ref)
        summary[mode]=dict(old=tally(baseline),**{k:v for k,v in data.items() if k!="records"})
        put(dest/(mode+"-old.json"),encoded(baseline))
        # Keep a full record for every candidate, not only successes.
        put(dest/(mode+".jsonl"),b"".join(
            (json.dumps(row,sort_keys=True,ensure_ascii=False,separators=(",",":"))+"\n").encode()
            for row in data["records"]))
        print(mode,summary[mode]["old"]["all"],data["all_candidates"]["all"],data["kept"]["all"])
    put(dest/"counts.json",encoded(summary))


def test():
    mid=list("حببدهجم")
    left=[["ف","ق"],["ج","ز"]]
    right=[["ب","غ"],["ح","ق"]]
    parts=[" ".join(left[0]+mid)," ".join(right[1])," ".join(left[1])]
    ch=[dict(id=1,verses=[dict(id=i+1,text=x) for i,x in enumerate(parts)]),
        dict(id=2,verses=[dict(id=1,text=" ".join(mid+right[0]))])]
    source=Reference(ch,"literal")
    j=junction("item","BB",left,mid,right,source,True)
    assert j["result"]=="crossed" and set(j["reference"])=={"AY"}
    assert j["reference"]["AY"][0]["last"]==(2,2)
    txt="".join(core(left[0],mid,right[1]))
    for i in range(len(txt)):
        for candidate in [txt[:i]+txt[i+1:],txt[:i]+"س"+txt[i+1:],txt[:i]+"س"+txt[i:]]:
            assert any(x["key"]==txt for x in source.near([candidate]))
    assert not source.lookup(left[1]+mid+right[0])
    assert source.lookup(mid) and not source.lookup(["ا"]+mid)
    assert Reference(ch,"no_alif").lookup(["ا"]+mid)
    print("Boundary, polarity, chapter and one-letter cases passed.",flush=True)


if __name__=="__main__":
    test()
    if len(sys.argv)>1:
        run(*map(Path,sys.argv[1:]))
