"""The first unique five words after, and the last before, a fixed address.

python3 -B meeting.py
python3 -B meeting.py COLLECTION QURAN_JSON trial/numbers/third-source.json NEW.json
"""
from collections import Counter, defaultdict
from pathlib import Path
import sys

from third_source import (REF, digest, encoded, put, load, portions, inclusion,
                          compare_words, key, hit)

LEDGER="6ce9359869242b172a6fc812ee8ff4cc63571c05adbe9fe7f255fc2b6cb84429"
METHODS=("waw-alif","written")
WIDTH=5
LIMIT=40
PREDICTION="29.5"


def verses(data):
    for c in data:
        for v in c["verses"]:
            words,=list(portions([(1,v["text"])]))
            yield f"{c['id']}.{v['id']}",words


def directory(records,method):
    texts={}
    at=defaultdict(list)
    for ref,words in records:
        assert ref not in texts
        seq=key(compare_words(words,method))
        texts[ref]=seq
        for p in range(len(seq)-WIDTH+1):
            at[seq[p:p+WIDTH]].append((ref,p))
    single={k:v for k,v in at.items() if len({a for a,b in v})==1}
    return single,texts


def match(window,index,method,after):
    lookup,verses=index
    t=compare_words(window,method)
    words=key(t)
    starts=range(len(words)-WIDTH+1)
    for p in (starts if after else reversed(starts)):
        w=words[p:p+WIDTH]
        entry=lookup.get(w)
        if not entry:
            continue
        ref=entry[0][0]
        source=verses[ref]
        candidates=[]
        for who,z in entry:
            assert who==ref
            lo,hi=0,WIDTH
            while z+lo>0 and p+lo>0 and source[z+lo-1]==words[p+lo-1]:
                lo-=1
            while z+hi<len(source) and p+hi<len(words) and source[z+hi]==words[p+hi]:
                hi+=1
            part=t[p+lo:p+hi]
            candidates.append(dict(length=hi-lo,ref_seed=z+1,ref_range=[z+lo+1,z+hi],
                                   span=hit(part)))
        distance=(window.index(t[p][1]) if after else
                  len(window)-1-window.index(t[p+WIDTH-1][2]))
        return dict(first=ref,seed=hit(t[p:p+WIDTH]),gap=distance,
                    words=words[p:p+WIDTH],all_extensions=candidates,
                    longest=max(x["length"] for x in candidates))
    return dict(first=None)


def examine(seq,i,j,indices):
    assert 0<=i<j<=len(seq)
    answer={}
    for after,window in ((False,seq[max(0,i-LIMIT):i]),(True,seq[j:j+LIMIT])):
        row={"available":len(window)}
        for m,index in indices.items():
            row[m]=match(window,index,m,after)
        answer["after" if after else "before"]=row
    return answer


def votes(rows,skip,rule):
    result={}
    for author in ("BB","BH"):
        groups=defaultdict(list)
        for r in rows:
            if r["family"] not in skip and r["pin"].startswith(author):
                groups[r["family"]].append(r)
        yes=Counter()
        decisions={}
        for group,sub in sorted(groups.items()):
            d={}
            for pos in ("before","after"):
                v=[k[pos][rule]["first"] for k in sub]
                d[pos]=v
                yes[pos]+=all(x==PREDICTION for x in v)
            decisions[group]=d
        a,b=yes["after"],yes["before"]
        result[author]=dict(families=len(groups),before=b,after=a,
                            numeric_screen=a>=2 and 2*a>=len(groups) and a>b,
                            by_family=decisions)
    return result


def run(base,quran,previous,dest):
    assert digest(quran.read_bytes())==REF and digest(previous.read_bytes())==LEDGER
    old=load(previous)
    todo=defaultdict(list)
    for r in old["records"]:
        if r["method"]=="written" and r["part"]=="ending":
            todo[r["pin"]].append(r)
    end=tuple(old["queries"]["written"]["ending"])
    assert len(end)==3 and sum(map(len,todo.values()))==18
    q=list(verses(load(quran)))
    assert len(q)==6236
    indices={m:directory(q,m) for m in METHODS}
    out=[]
    for pin,family,paras in inclusion.readings(base):
        if pin not in todo:
            continue
        for seq in portions(paras):
            for i,w in enumerate(seq[:-2]):
                if tuple(x.normal for x in seq[i:i+3])!=end:
                    continue
                a,b,c=ch=seq[i:i+3]
                where=[a.par,a.position,c.par,c.position]
                prior,=[r for r in todo[pin] if r["location"]==where]
                assert prior["family"]==family and prior["original"]==[x.written for x in ch]
                todo[pin].remove(prior)
                out.append(dict(pin=pin,family=family,place=where,
                                **examine(seq,i,i+3,indices)))
    assert len(out)==18 and not any(todo.values())
    exclude={r["family"] for r in out if r["pin"]=="BH00005"}
    assert len(exclude)==1
    more=exclude|{r["family"] for r in out if r["pin"] in ("BB00003","BH00373")}
    assert len(more)==3
    report={}
    for m in METHODS:
        report[m]={}
        for tag,skip in (("new",exclude),("less_seen",more)):
            d=votes(out,skip,m)
            report[m][tag]=dict(exclude=sorted(skip),**d)
            print(m,tag,[(a,t["families"],t["before"],t["after"]) for a,t in d.items()])
    counts={m:len(table) for m,(table,texts) in indices.items()}
    put(dest,encoded(dict(results=report,records=out,unique_keys=counts,
                          reference=REF,input=LEDGER,predicted=PREDICTION)))


def examples():
    def seq(v):
        x,=list(portions([(1,v)]))
        return x
    a="العلم و الحكمة في قلوب الناس"
    b="بيوت في الجبل هادئة ما رأيتها قط"
    c="كان هناك باب دونه سياج"
    d="الشعر و الفكر و العلم"
    e="الشعر والفكر والعلم"
    def ref(line):
        return directory([(str(j),seq(x)) for j,x in enumerate(line)],"written")
    ix=ref([a,b,c,c])
    t=seq(c+" ثم "+a+" ثم "+b)
    def trial(t,d=True,i=ix,m="written"):
        return match(t,i,m,d)
    assert trial(t)["first"]=="0" and trial(t,False)["first"]=="1"
    assert trial(t)["longest"]==6 and trial(t,False)["longest"]==7
    assert trial(seq(c))=={"first":None} and trial([])=={"first":None}
    assert trial(seq(c),True,ref([c+" "+c]))["longest"]==5
    assert len(trial(seq(c),False,ref([c+" "+c]))["all_extensions"])==2
    phrase=d+" في الليل الطويل"
    same=e+" في الليل الطويل"
    j=directory([("test",seq(phrase))],"waw-alif")
    assert trial(seq(same),True,j,"waw-alif")["longest"]==6
    assert trial(seq(same),True,ref([phrase]))["first"] is None
    for before in (35,36):
        x=seq("باب "+"حول "*before+c)
        m=examine(x,0,1,{"written":ref([c])})
        assert (m["after"]["written"]["first"]=="0")==(before==35)
    row=dict(pin="BB1",family="B1",before={"written":{"first":None}},
             after={"written":{"first":"29.5"}})
    missing=dict(row,after=row["before"])
    assert votes([row,missing],set(),"written")["BB"]["after"]==0
    assert votes([row,row],set(),"written")["BB"]["after"]==1
    assert votes([row],{"B1"},"written")["BB"]["families"]==0
    print("Passed competing verses, repeated seeds, splits, distance and votes.")


if __name__=="__main__":
    examples()
    if len(sys.argv)>1:
        run(*map(Path,sys.argv[1:]))
