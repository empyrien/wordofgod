"""The verbs of the response, not the names of the five actions.
Read praise-plan.md. No use of English to select a place.
Run with no arguments to test the examples, or with
  python3 -B praise.py COLLECTION QURAN_JSON PRAYERS NEW_DIR
"""
from collections import Counter
import json
from pathlib import Path
from itertools import product, permutations
from typing import NamedTuple
import sys

from actions import pieces, inclusion
from check_actions import streams
from order_check import put, encoded

ROOTS=dict(zip("SQWMBKHLNJTVR","سبح قدس وحد عظم كبر عرف حمد هلل نزه مجد شكر وصف شرك".split()))
NOUNS=dict(zip("SQWMBKHLNJTVR","تسبيح تقديس توحيد تعظيم تكبير عرفان تحميد تهليل تنزيه تمجيد شكر وصف اشراك".split()))
GROUP={"BB00078":7,"BB00005":1337}
EXCLUDE={inclusion.GROUPS[x]["main"] for x in (*GROUP,"BH00004","BH00033","BH00074","BH00217")}
PANELS=("BB","BH","AB","Quran","prayers")
COUNT=dict(zip(PANELS,(651,11661,10908,114,10)))
PATTERNS=("SQWMB","KSQWB","KSQWMB")
GAP=16
S1="singular"
P1="plural"
P2="address"
VN="noun"
TAGS=(S1,P1,P2,VN)


class Form(NamedTuple):
    tag: str
    key: str
    ending: str
    body: str
    note: str


class Hit(NamedTuple):
    at: int
    form: Form


def vocabulary():
    verbs,nouns={},{}
    def add(table,tag,key,stem,ending="",note=""):
        for pre in ("","و","ف"):
            value=Form(tag,key,ending,stem+ending,note)
            assert pre+value.body not in table
            table[pre+value.body]=value
    for key,root in ROOTS.items():
        for end in ("ك","نك"):
            add(verbs,S1,key,"ا"+root,end)
            add(verbs,P1,key,"ن"+root,end)
        for end in ("وا","ون","ن"):
            add(verbs,P2,key,"ت"+root,end)
            add(verbs,P2,key,"ت"+root+end+"الله","","attached")
        for end in ("","ك","ه","ي","نا","كم","هم","ها"):
            add(nouns,VN,key,NOUNS[key],end)
        add(nouns,VN,key,"ال"+NOUNS[key])
    for key in "WB":
        add(verbs,S1,key,"ا"+ROOTS[key],"تك","exception")
    return verbs,nouns


VERB,NOUN=vocabulary()
SPECIAL={word for word,item in VERB.items() if item.note=="exception"}


def endings(form):
    if form.note=="attached":
        return form.body[4:-4]
    return form.ending


def expected_after(q):
    if q.tag==S1:
        return "اوحدنك"
    if q.tag==P1:
        return "نوحدنك"
    if q.tag==P2:
        return "توحد"+endings(q)
    return ""


def reference(folder):
    # A continuous run of eight normalized words. No across-gap references.
    blocks=set()
    for pin,group,paras in inclusion.readings(folder,"BB"):
        if pin in GROUP:
            for run in pieces((i,t) for i,t in paras if i==GROUP[pin]):
                for j in range(len(run)-7):
                    blocks.add(tuple(t.norm for t in run[j:j+8]))
    assert blocks
    return blocks


def flagged(seg,js,blocks,end=None):
    # js are 0-based positions. By default retain all words up to the end
    # of the cue, never use later words in deciding eligibility.
    end=max(js) if end is None else end
    for j in js:
        for i in range(max(0,j-7),min(j+1,end-6)):
            if tuple(w.norm for w in seg[i:i+8]) in blocks:
                return True
    return False


def runs(events):
    # Each event belongs to a unique verb template, or to the noun-only stream.
    # Repeating an anchor at or before the limit extends the cluster.
    out=[]
    for z in events:
        if out:
            last=out[-1][-1]
            if last.form.tag!=z.form.tag or z.at-last.at>GAP:
                yield out
                out=[]
        if not out or out[-1][0].form.key!=z.form.key:
            out.append([])
        out[-1].append(z)
    if out:
        yield out


def point(seg,z):
    w=seg[z.at]
    return [w.par,w.word,w.text,z.form.key,z.form.note]


def visible(seg,pos):
    return [w.norm for w in seg[pos:pos+2]]


def echo_at(seg,start):
    x=start+1
    if x>=len(seg):
        return None
    if seg[x].norm=="عما":
        return x
    if seg[x].norm not in ("عن","فوق"):
        return None
    x+=1
    if x<len(seg) and seg[x].norm=="كل":
        x+=1
    return x if x<len(seg) and seg[x].norm=="ما" else None


def echo(seg,z,refs):
    j=echo_at(seg,z.at)
    if j is None:
        return None
    # Require the words exactly where predicted. In particular QAD +/- an
    # attached waw cannot count as the forecast form.
    found=visible(seg,j+1)
    body=ROOTS[z.form.key]+"ك"
    expected=(["قد"] if z.form.key in "SQW" else [])+[body]
    def prefix(arr):
        return found[:len(arr)]==arr
    return dict(tag=z.form.tag,key=z.form.key,marker=[seg[j].par,seg[j].word],
                first=point(seg,z),frame=[t.text for t in seg[z.at:j+1]],next=found,
                shared=flagged(seg,[j],refs,j),expected=expected,correct=prefix(expected),
                first_correct=prefix(expected[:1]),always=prefix(["قد",body]),never=prefix([body]),
                verb=prefix([body]) or prefix(["قد",body]),
                describe=prefix(["يصفون"]),associate=prefix(["يشركون"]))


def scan_segment(seg,refs,exceptions=True):
    solo,anchors,orders,echoes,preps=[],[],[],[],[]
    for table in (VERB,NOUN):
        hits=[Hit(i,table[t.norm]) for i,t in enumerate(seg) if t.norm in table and
              (exceptions or t.norm not in SPECIAL)]
        for z in hits:
            if z.form.tag in (S1,P1) and z.form.key in "SQWMB":
                nextword=seg[z.at+1].norm if z.at+1<len(seg) else "-"
                prep=("عن" if nextword=="عما" else nextword) if nextword in ("عن","فوق","عما") else "-"
                preps.append((z.form.key,prep))
                candidate=echo(seg,z,refs)
                if candidate:
                    echoes.append(candidate)
        for groups in runs(hits):
            items=[g[0] for g in groups]
            keys="".join(z.form.key for z in items)
            for i,z in enumerate(items):
                tag,k=z.form.tag,z.form.key
                if k in "SQW":
                    solo.append(dict(key=k,tag=tag,first=point(seg,z),after=keys[i+1:i+2] or "-",
                                     shared=flagged(seg,[z.at],refs)))
                # No unobserved word selects an SQ or QS row.
                pair=keys[i:i+2]
                if pair in ("SQ","QS"):
                    q=items[i+1]
                    follow=items[i+2:i+5]
                    act=keys[i+2:i+5]
                    want=expected_after(q.form) if pair=="SQ" else ""
                    first=act[:1] or "-"
                    cue=[a.at for a in groups[i]]+[q.at]
                    rendered=[[point(seg,v) for v in g] for g in groups[i:i+5]]
                    anchors.append(dict(tag=tag,pair=pair,first=point(seg,z),bundle=rendered,
                                       answer=first,tail=act,expected=want,
                                       exact=bool(want and follow and follow[0].form.body==want),
                                       shared=flagged(seg,cue,refs),letter=act=="WMB",
                                       modes=act.startswith("WB")))
                for kind in PATTERNS:
                    value=keys[i:i+len(kind)]
                    if len(kind)==len(value) and set(value)==set(kind):
                        orders.append(dict(tag=tag,pattern=kind,order=value,
                                           terms=[point(seg,w) for w in items[i:i+len(kind)]]))
    return solo,anchors,orders,echoes,preps


def unique(rows,fields):
    # Rows sorted on collection, pin, segment and written address by caller.
    kept={}
    for r in rows:
        key=(r["family"],)+tuple(r[k] for k in fields)
        kept.setdefault(key,r)
    return list(kept.values())


def evaluate(rows):
    measured={}
    for panel in PANELS:
        prep=[]
        area=[r for r in rows if r["panel"]==panel and not r["seen"]]
        for r in area:
            if "preps" in r:
                prep.extend(r["preps"])
        area=[r for r in area if "kind" in r]
        singles=unique([r for r in area if r["kind"]=="solo"],("tag","key"))
        singles=[r for r in singles if not r["shared"]]
        pairs=[r for r in area if r["kind"]=="pair"]
        within=unique([r for r in area if r["kind"]=="echo"],())
        a={"sites":{},"pairs":{},"next":{},"words":{}}
        for name in ("verb",VN):
            group=[r for r in pairs if (r["tag"]==VN)==(name==VN)]
            for cue in ("SQ","QS"):
                all_cues=[r for r in group if r["pair"]==cue]
                first=unique(all_cues,())
                clean=[r for r in first if not r["shared"]]
                code=name+"_"+cue
                data={"all":len(all_cues),"families":len(first),"before_flag":Counter(r["answer"] for r in first),
                      "testing":len(clean),"next":Counter(r["answer"] for r in clean),
                      "literal":sum(r["exact"] for r in clean),
                      "letter":sum(r["letter"] for r in clean),"modes":sum(r["modes"] for r in clean)}
                if name=="verb" and cue=="SQ":
                    for r in clean:
                        counts=Counter(u["after"] for u in singles if u["family"]!=r["family"]
                                       and u["tag"]==r["tag"] and u["key"]=="S" and u["after"]!="Q")
                        rival=min(counts,key=lambda k:(-counts[k],k)) if sum(counts.values())>=5 else None
                        r.update(compares=sum(counts.values()),modal=rival,modal_wins=rival==r["answer"],
                                 joint=bool(r["exact"] and (r["modes"] if r["tag"]==P2 else r["letter"])))
                    data.update(modal=sum(r["modal_wins"] for r in clean),available=sum(bool(r["modal"]) for r in clean),
                                joint_by_address=Counter("address" if r["tag"]==P2 else "first" for r in clean if r["joint"]))
                a["sites"][code]=clean
                a["pairs"][code]=data
        for tag,key in product(TAGS,"SQW"):
            a["next"][tag+"_"+key]=Counter(r["after"] for r in singles if r["tag"]==tag and r["key"]==key)
        clean=[r for r in within if not r["shared"]]
        a["words"]["families"]=len(within)
        a["words"]["testing"]=len(clean)
        a["words"]["roots"]=Counter(r["key"] for r in clean)
        for flag in ("first_correct","correct","always","never","verb","describe","associate"):
            a["words"][flag]=sum(r[flag] for r in clean)
        a["sites"]["echo"]=clean
        a["preps"]={k:Counter(t for key,t in prep if k==key) for k in "SQWMB"}
        a["full"]={}
        for kind in PATTERNS:
            for style in ("verb",VN):
                a["full"][kind+"_"+style]=Counter(r["order"] for r in area if r["kind"]=="order" and
                                                    r["pattern"]==kind and (r["tag"]==VN)==(style==VN))
        measured[panel]=a
    a,b=[measured[k]["pairs"]["verb_SQ"] for k in ("BB","BH")]
    def passes(q):
        m=q["testing"]
        return (m>=5 and q["literal"]>=3 and q["next"]["W"]>m/2 and
                q["available"]==m and q["next"]["W"]>max(q["modal"],q["next"]["L"]))
    first=(a["joint_by_address"]+b["joint_by_address"])
    chain=passes(a) and passes(b) and all(first[tag]>=2 for tag in ("first","address"))
    a,b=[measured[k]["words"] for k in ("BB","BH")]
    echo=all(q["testing"]>=5 and len(q["roots"])>=2 and q["correct"]>q["testing"]/2 for q in (a,b))
    echo=echo and all(a["correct"]+b["correct"]>a[f]+b[f] for f in ("always","never"))
    return dict(chain=chain,echo=echo,panels=measured)


def measure(folder,quran,prayers,dest):
    dest.mkdir(exist_ok=False)
    put(dest/"dictionary.json",encoded(dict(verbs=VERB,nouns=NOUN,exclude=sorted(EXCLUDE))))
    refs=reference(folder)
    counts,rows=Counter(),[]
    occurrences=Counter()
    for panel,pin,family,paras in streams(folder,quran,prayers):
        counts[panel]+=1
        seen=panel in ("BB","BH") and family in EXCLUDE
        for number,seg in enumerate(pieces(paras),1):
            if not any(t.norm in VERB or t.norm in NOUN for t in seg):
                continue
            a=scan_segment(seg,refs)
            exception=any(t.norm in SPECIAL for t in seg)
            b=scan_segment(seg,refs,False) if exception else a
            meta=dict(panel=panel,pin=pin,family=family,segment=number,seen=seen)
            for t in seg:
                if t.norm in VERB and VERB[t.norm].note:
                    occurrences[(panel,VERB[t.norm].note)]+=1
            for code,part in ((1,a),(2,b)) if a!=b else ((3,a),):
                for what,group in zip(("solo","pair","order","echo"),part[:4]):
                    rows.extend(dict(r,kind=what,use=code,**meta) for r in group)
                if part[-1]:
                    rows.append(dict(meta,use=code,preps=part[-1]))
    assert counts==COUNT
    rows.sort(key=lambda r:(r["panel"],r["pin"],r["segment"],r.get("first",[0,0])[:2]))
    put(dest/"manifest.json",encoded(dict(total=counts,forms=sorted((p,f,v) for (p,f),v in occurrences.items()))))
    for use,k in ((1,"primary"),(2,"strict")):
        use_rows=[dict(r) for r in rows if r["use"] & use]
        study=evaluate(use_rows)
        print(k,"chain",study["chain"],"echo",study["echo"])
        for name,p in study["panels"].items():
            v=p["pairs"]["verb_SQ"]
            print(name,v["testing"],dict(v["next"]),v["literal"],"echo",p["words"]["testing"],p["words"]["correct"])
        put(dest/(k+".json"),encoded(study))
    # Reconstruct each summary from the records with 'use' 1 and 3 for
    # primary, and 2 and 3 for strict. Do not publish continuous source text.
    put(dest/"cases.jsonl",b"".join((json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"))+"\n").encode() for v in rows))


def check():
    def probe(t,ex=True):
        return [scan_segment(seg,set(),ex) for seg in pieces([(1,t)])]
    def anchors(t,ex=True):
        return [a for values in probe(t,ex) for a in values[1]]
    for t,pattern,lit in (
        ("اسبحنك عن كل ما قد سبحك و اقدسنك عن كل ما قد قدسك اوحدتك اعظمنك اكبرتك","WMB",False),
        ("وتعرفوا الله و تسبحوا الله و تقدسوا الله وتوحدوا الله وتكبرواالله","WB",True),
        ("نسبحك ونقدسك لك ونوحدنك و نعظمنك ونكبرنك","WMB",True),
        ("تسبحون وتقدسون وتوحدواالله وتكبرون","WB",False),
        ("واسبحك واقدسك واشكرك واوحدنك","TW",False),
        ("تسبحن وتقدسن وتوحدن","W",True),
        ("سبحانك اسبحك واقدسك","",False),
        ("واسبحك واقدسك وتوحدن","",False),
        ("تسبيحا تسبيحك وتقديسه ثم التوحيد والتكبير","WB",False)):
        d=anchors(t)[0]
        assert d["tail"]==pattern and d["exact"]==lit,(d,t)
    for mid in (" … "," انتهى ","..." ," و احمدك "," نسبحك "," ثم"*16+" "):
        assert not anchors("اسبحك"+mid+"اقدسك")
    assert anchors("اسبحك"+" ثم"*15+" اقدسك اوحدتك",False)[0]["answer"]=="-"
    assert anchors("تسبحواالله وتقدسواالله وتوحدوا")[0]["exact"]
    assert not anchors("وحدك قدسك سبحانك و تقديسا")
    assert probe("اسبحك عما قد سبحك")[0][3][0]["correct"]
    assert not probe("اسبحك عما سبحك")[0][3][0]["correct"]
    assert probe("اعظمنك فوق كل ما عظمك")[0][3][0]["correct"]
    assert probe("نقدسنك عن ما انتهى قد قدسك")[0][3][0]["next"]==[]
    for order in permutations("KSQWMB"):
        t=" و ".join("ا"+ROOTS[r]+"ك" for r in order)
        values=probe(t)[0][2]
        assert [v["order"] for v in values if len(v["order"])==6]==["".join(order)]
    assert all(s["tag"]=="address" for s in probe("تسبحون و تقدسون توحدون")[0][1])
    # An eight-token comparison is independent of a later correct answer.
    seg=next(pieces([(1,"ثم ثم ثم ثم ثم ثم اسبحك واقدسك اوحدنك")]))
    old=tuple(w.norm for w in seg)
    assert flagged(seg,[6,7],{old[:8]}) and not flagged(seg,[6,7],{old[1:]})
    assert not evaluate([])["chain"] and not evaluate([])["echo"]
    print("Illustrations, empty and truncated cases, changes of person and 720 orders passed.")


if __name__=="__main__":
    check()
    if len(sys.argv)>1:
        measure(*map(Path,sys.argv[1:]))
