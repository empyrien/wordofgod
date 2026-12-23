"""Check the verse lookup using a second, inverted search.
python3 -B check_verse.py QURAN_JSON trial NEWLY_CREATED_RESULT_DIRECTORY TO_SAVE
TO_SAVE must not exist. The result directory comes from prior_verse.py.
Compare those saved tables to trial/verse with diff -r.
"""
import csv
from collections import Counter,defaultdict
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from pathlib import Path
import sys

from order_check import encoded,put,load,digest
import study


def query(words,loose):
    s="".join("".join(study.normalize(w).split()) for w in words)
    return s.replace("ا","") if loose else s


def phrases(where,loose,need,one):
    """Enumerate all reference spans, instead of visiting reference prefixes for each candidate.
    For an edit check, enumerate all strings at distance one before traversing the reference.
    """
    letters=set(query([v["text"] for ch in where for v in ch["verses"]],loose))
    alt=defaultdict(set)
    for s in one:
        for i in range(len(s)+1):
            left,right=s[:i],s[i:]
            if right:
                alt[left+right[1:]].add(s)
            for c in letters:
                alt[left+c+right].add(s)
                if right and right[0]!=c:
                    alt[left+c+right[1:]].add(s)
    found=defaultdict(list)
    almost=defaultdict(list)
    smallest=min(map(len,need))-1
    longest=max(map(len,need))+1
    for chapter in where:
        words=[]
        for v in chapter["verses"]:
            i=0
            for w in v["text"].split():
                if query([w],False):
                    i+=1
                if query([w],loose):
                    words.append((query([w],loose),[v["id"],i],w))
        for i,(_,start,_) in enumerate(words):
            seq=""
            for j in range(i,len(words)):
                seq+=words[j][0]
                if len(seq)>longest:
                    break
                if len(seq)<smallest or (seq not in need and seq not in alt):
                    continue
                match=dict(chapter=chapter["id"],key=seq,first=start,last=words[j][1],
                           words=" ".join(r[-1] for r in words[i:j+1]))
                if seq in need:
                    found[seq].append(match)
                for s in alt.get(seq,()):
                    almost[s].append(match)
    return found,almost


def questions(row,loose):
    arms=row["arms"]
    middle=arms["mid"]
    assert len(middle)==7
    return dict(M=query(middle,loose),
                **{"AB"[i]+"XY"[j]:query(arms["left"][i][-2:]+middle+arms["right"][j][:2],loose)
                   for i,j in product(range(2),repeat=2)})


def test(quran,trial,actual,dest):
    counts=load(actual/"counts.json")
    assert digest(quran.read_bytes())==counts["quran"]
    where=load(quran)
    prior=load(trial/"far"/"window32.json")
    assert len(where)==114 and len(prior)==64
    saved={}
    informative={}
    hashes={p.name:digest(p.read_bytes()) for p in actual.iterdir() if p.is_file()}
    dest.mkdir(exist_ok=False)
    for file in ("counts.json","literal-old.json","no_alif-old.json"):
        put(dest/file,(actual/file).read_bytes())
    for mode in ("literal","no_alif"):
        loose=mode=="no_alif"
        old=load(actual/(mode+"-old.json"))
        fresh=[json.loads(t) for t in (actual/(mode+".jsonl")).read_text().splitlines()]
        assert len(fresh)==8456 and set(old)==set(prior)
        for tag,z in prior.items():
            x=z["shown"]
            old[tag]["arms"]={"left":x["left"],"mid":x["middle"][0],"right":x["right"]}
        allrows=list(old.values())+fresh
        texts={x["label"]:questions(x,loose) for x in allrows}
        assert len(texts)==len(allrows)
        need={s for group in texts.values() for s in group.values()}
        one=set() if loose else {s for k in old for v,s in texts[k].items() if v!="M"}
        hits,near=phrases(where,loose,need,one)
        informative[mode]=[]
        for row in allrows:
            key=row["label"]
            q=texts[key]
            assert hits[q["M"]]==row["middle"]
            match={k:hits[s] for k,s in q.items() if k!="M" and hits[s]}
            close={k:near[s] for k,s in q.items() if k!="M" and near[s]} if key in old else {}
            assert match==row["reference"] and close==row["one_edit"]
            signs={k in ("AX","BY") for k in match}
            verdict="both" if len(signs)>1 else "original" if True in signs else "crossed" if signs else "neither"
            assert row["result"]==verdict
            if key in old:
                continue
            assert key==digest(("prior-verse-1/"+" ".join(row["arms"]["mid"])).encode())
            short=[f"{p}/{f}/{para}/{word}" for p,f,para,word in row["coords"]]
            saved.setdefault(key,{"id":key,"a":short[0],"b":short[1]})
            assert saved[key]["a"]==short[0] and saved[key]["b"]==short[1]
            saved[key].update({mode:verdict,mode+"_middle":len(row["middle"]),mode+"_status":row["status"]})
            if row["middle"] or match:
                informative[mode].append(row)
        assert len(saved)==len(fresh) and list(saved)==sorted(saved)
        print(mode,len(allrows)*4,"spans plus",len(allrows),"middles and",len(one),"one-edit queries verified")
    table=StringIO()
    write=csv.DictWriter(table,fieldnames=list(next(iter(saved.values()))),lineterminator="\n")
    write.writeheader()
    write.writerows(saved.values())
    put(dest/"all.csv",table.getvalue().encode())
    put(dest/"matches.json",encoded(informative))
    put(dest/"raw-hashes.json",encoded(hashes))


if __name__=="__main__":
    test(*map(Path,sys.argv[1:]))
