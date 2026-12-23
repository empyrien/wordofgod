"""Verify membership using a second index, a second match algorithm and an independent split.

Use the common project normalization once on an entire passage, without
the production word cache, graph, ids or inverted lookup. Make a separate
entry on each side of a gap. Only the portable membership predicate is
shared with the coordinator's checks on artificial data. Source spellings
are assessed separately with the positions that survive normalization.
"""
from array import array
from collections import Counter,defaultdict
from hashlib import sha256
import argparse
import json
from pathlib import Path
import re

import study
from membership import presence, positions_of, quotas
from predict import normalize


def fold(s):
    trans=str.maketrans("ةؤئپچژگ","هويبجزك","ء")
    st=s.translate(trans)
    # Use the comparison-length condition in the operational specification.
    if s.startswith("و") and len(st)>=3:
        st=st[1:]
    return "" if st=="و" else st


def separate(rows):
    """Yield each uninterrupted run and the paragraph-word locations in the inventory.

    No splitting at paragraph breaks. A bare waw/hamza contributes to
    the written word count only, and not to the comparable word count.
    """
    keys=[]
    coords=[]
    cache={}
    for p,paragraph in rows:
        i=0
        for j,portion in enumerate(re.split(r'(?:…|\.{3,})',paragraph)):
            if j:
                if keys:
                    yield keys,coords
                keys,coords=[],[]
            for word in normalize(portion).split():
                i+=1
                if word=="انتهي":
                    if keys:
                        yield keys,coords
                    keys,coords=[],[]
                    continue
                if word not in cache:
                    cache[word]=fold(word)
                k=cache[word]
                if k:
                    keys.append(k)
                    coords.append((p,i))
    if keys:
        yield keys,coords


def deal(label):
    return int(sha256(("opus-third/"+label).encode("utf8")).hexdigest(),16)%3


def valid(bits,keys):
    # Overlap, three of four left, three of four right. A necessary
    # condition only. Repeated words may occupy just one place at this step.
    if not keys:
        raise ValueError("at least one word is required")
    k=len(keys)-8
    masks=[]
    for tokens,n in zip((keys[:4],keys[4:4+k],keys[-4:]),quotas(keys)):
        miss=len(tokens)-n
        enough=[-1]*(miss+1)
        for token in tokens:
            b=bits.get(token,0)
            enough=[enough[0]&b]+[(enough[j]&b)|enough[j-1] for j in range(1,miss+1)]
        masks.append(enough[miss])
    result=masks[0]&masks[1]&masks[2]
    while result:
        bit=result & -result
        yield bit.bit_length()-1
        result-=bit


def matched(source,rows):
    """A separate sequence index on only the vocabulary in the submitted claims."""
    vocab={w for row in rows for w in row["words"]}
    cache={w:w for w in vocab}
    bits=defaultdict(int)
    have=Counter()
    payload=[]
    for pin,fam,paragraphs in source:
        for words,coords in separate(paragraphs):
            have["runs"]+=1
            have["tokens"]+=len(words)
            if len(words)<11:
                continue
            if not vocab:
                continue
            seq=[cache.get(w) for w in words]
            signature=set(seq)
            signature.discard(None)
            mask=1<<len(payload)
            for w in signature:
                bits[w]|=mask
            payload.append((pin,fam,seq,array("I",(a for a,b in coords)),array("I",(b for a,b in coords))))
    result={}
    for row in rows:
        key=row["id"]
        answer={}
        terms=tuple(row["words"])
        for j in valid(bits,terms):
            pin,fam,seq,para,word=payload[j]
            have["segments compared"]+=1
            where=positions_of(seq)
            val=presence(terms,where)
            if val is None:
                continue
            a,b=val
            def coords(t):
                return [para[t],word[t]]
            current=answer.setdefault(pin,{"family":fam,"from":coords(a),"to":coords(b-1),"exact":[]})
            rare=min(range(len(terms)),key=lambda i:len(where.get(terms[i],())))
            for z in where.get(terms[rare],()):
                i=z-rare
                if i>=0 and tuple(seq[i:i+len(terms)])==terms:
                    current["exact"].append([coords(i),coords(i+len(terms)-1)])
        result[key]=answer
    return result,have


def inventory(source,panel):
    # Import after study to ensure that predict has already resolved.
    import sys
    sys.path.insert(0,str(Path(study.__file__).resolve().parents[1]/"all-records"))
    import inclusion
    for pin,fam,paras in inclusion.readings(source):
        if deal(fam)==panel:
            yield pin,fam,paras


def audit(folder,source,inputs=inventory):
    asked=sorted(study.frozen_rows(folder,"assigned"),key=lambda x:x["id"])
    scored={r["id"]:r for r in study.frozen_rows(folder,"opened")}
    assert set(scored)=={r["id"] for r in asked}
    # Run on all positives, check at least 32 misses per kind per part.
    # For manageable sizes simply check all of them.
    tallies=Counter()
    positions=[]
    for n in range(3):
        rows=[]
        for kind in study.TESTED:
            group=[r for r in asked if r["round"]==n and r["kind"]==kind]
            pos=[r for r in group if scored[r["id"]]["found"]]
            neg=[r for r in group if not scored[r["id"]]["found"]]
            rows.extend(pos)
            rows.extend(neg if len(group)<=1000 else neg[:32])
            tallies[kind+" possible"]+=len(group)
        independent,meta=matched(inputs(source,n),rows)
        tallies.update(meta)
        for r in rows:
            key=r["id"]
            k=r["kind"]
            truth={j["pin"]:j for j in scored[key]["texts"]}
            actual=independent[key]
            if set(actual)!=set(truth):
                raise ValueError((n,k,key,sorted(actual),sorted(truth)))
            assert bool(truth)==scored[key]["found"]
            tallies[k+" checked"]+=1
            tallies[k+" hits"]+=int(bool(truth))
            tallies[k+" exact"]+=int(any(v["exact"] for v in actual.values()))
            for pin,row in sorted(actual.items()):
                assert row["family"]==truth[pin]["family"]
                assert deal(row["family"])==n
                assert not truth[pin]["unbroken"] or row["exact"]
                if "exact_anywhere" in truth[pin]:
                    assert bool(truth[pin]["exact_anywhere"])==bool(row["exact"])
                positions.append({"round":n,"kind":k,"id":key,"pin":pin,"exposed":bool(r["exposed"]),**row})
    return {"audit":dict(sorted(tallies.items())),"positions":positions}


def selftest():
    import check
    d=check.pipeline()
    def source(_,n):
        return ((pin,fam,ps) for pin,fam,ps in d["made"] if deal(fam)==n)
    trial=audit(d["out"]/"k7",None,source)
    print(trial["audit"])
    return trial


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for field in ("folder","source","result"):
        cli.add_argument(field,type=Path,nargs="?")
    args=cli.parse_args()
    if args.folder is None:
        selftest()
    else:
        review=audit(args.folder,args.source)
        print(review["audit"])
        with args.result.open("x",encoding="utf8") as fp:
            fp.write(json.dumps(review,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
