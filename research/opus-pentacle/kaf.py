"""Score the previously committed literal forecast in BB00011, paragraphs 295–296."""
import argparse
from collections import Counter
from functools import lru_cache
from itertools import permutations, product, takewhile
import json
from pathlib import Path
import re

from orders import BIDI, mark_list
from mim import normalize
import precedents

HERE=Path(__file__).resolve().parent
FROZEN="قوله مسائله شرفه سلطانه ملكه علوه مننه اياته ظهوراته تجلياته دلالاته شئوناته".split()


def get(source):
    for key,family,rows in precedents.inclusion.readings(source):
        if key=="BB00011":
            return {i:normalize(s.translate(BIDI)) for i,s in rows if i in (295,296)}
    raise KeyError("BB00011")


def frames(raw):
    no=re.split(r"(?:^| )يا من لا يعلم ",raw[295])
    assert not no[0]
    first=[s.split()[1] for s in no[1:] if s.startswith("احد ")]
    assert len(no[1:])==31 and len(first)==25 and first[13:]==FROZEN
    result=[]
    words=raw[296].split()
    starts=[i for i,w in enumerate(words) if w in ("يا","ويا")]
    later=[]
    for i,j in zip(starts,starts[1:]+[len(words)]):
        assert words[i+1]=="من"
        frame=words[i+2:j]
        m=list(mark_list(frame,True))
        if len(result)<13:
            assert len(m)==1
            a,b,label=m[0]
            last=frame[b+1:]
            assert len(last)>=2 and last[-1].startswith("و")
            group=last[:-1]+[last[-1][1:]]
            result.append({"place":"296."+str(i+1),"cue":words[i],"verb":" ".join(frame[:a]),
                           "marker":label,"ending":group})
        else:
            # No unreported later instance of the tested prefix after the break.
            assert not (m and frame[:m[0][0]]==["يعلم"])
            later.append({"place":"296."+str(i+1),"marker":bool(m),"verb":frame[0]})
    assert len(result)==13 and not later[0]["marker"]
    return first,result,later


def controls():
    for line in (HERE.parent/"paired-invocations"/"plan.md").read_text().splitlines():
        if not line.startswith(("- Calendar","- Dawn")):
            continue
        dawn="Dawn" in line
        prefix=("بهاء جمال جلال عظمة" if dawn else "بهاء جلال جمال عظمة").split()
        reference=prefix+line.split(". ")[-1].split()
        # In the same third-person possessive form as the prediction. Use spelling
        # as seen in paragraph 295, including the seat of hamza. No stem merging.
        values=[(w[:-1]+"ت" if w.endswith("ة") else w.replace("ء","ئ"))+"ه" for w in reference]
        assert len(values)==19 and values[13]=="قوله"
        yield "dawn" if dawn else "calendar",values


def pairs(words):
    return [(words[i],words[i+1]) for i in range(0,len(words)-1,2)]


def alignment(A,B):
    """One literal longest common subsequence. Indices start at one. Never combine words."""
    @lru_cache(None)
    def best(i,j):
        if i==len(A) or j==len(B):
            return ()
        if A[i]==B[j]:
            return ((i+1,j+1,A[i]),)+best(i+1,j+1)
        return max(best(i+1,j),best(i,j+1),key=len)
    matched=best(0,0)
    def rest(words,k):
        return [(i,w) for i,w in enumerate(words,1) if not any(m[k]==i for m in matched)]
    return {"matches":matched,"n":len(matched),"not_aligned_from_first":rest(A,0),
            "not_aligned_from_second":rest(B,1),"absent":list((Counter(A)-Counter(B)).elements()),
            "introduced":list((Counter(B)-Counter(A)).elements())}


def count(pred,actual):
    return sum(x==y for x,y in zip(pred,actual))


def permute(pred,actual):
    """Hold the actual text fixed, including missing clauses, and permute predicted pairs."""
    counts={s:Counter() for s in ("intact","reversed","either")}
    for ordered in permutations(pred):
        for rev in product((False,True),repeat=len(pred)):
            equivalent=tuple(v[::-1] if r else v for v,r in zip(ordered,rev))
            hits=count(equivalent,actual)
            counts["either"][hits]+=1
            if not any(rev):
                counts["intact"][hits]+=1
            if all(rev):
                counts["reversed"][hits]+=1
    return {mode:dict(sorted(v.items())) for mode,v in counts.items()}


def evaluate(pred,after,all_after):
    slots=after+[()]*(len(pred)-len(after))
    hit=[j for j,t in enumerate(pred,1) if slots[j-1]==t]
    correct=[2*i+j+1 for i,t in enumerate(pred) for j,w in enumerate(t)
             if len(slots[i])>j and slots[i][j]==w]
    continuous=sum(1 for _ in takewhile(lambda q:q[0]==q[1],zip(pred,slots)))
    incipit=sum(1 for _ in takewhile(bool,(j in correct for j in range(1,2*len(pred)+1))))
    return {"predicted":pred,"observed_clauses":len(after),"pairs":hit,"word_slots":correct,
            "unseen_pairs":[i for i in hit if i!=1],"unseen_slots":[i for i in correct if i!=1],
            "words_from_the_start":incipit,"pairs_from_the_start":continuous,
            "anywhere":[[i,j] for i,r in enumerate(pred,1) for j,s in enumerate(all_after,1) if r==s],
            "orders":permute(pred,after),"after_first":permute(pred[1:],after[1:]),
            "deletions":alignment([w for r in pred for w in r],[w for r in after for w in r])}


def score(data):
    first,following,later=frames(data)
    initial=list(takewhile(lambda q:q["verb"]=="يعلم",following))
    assert len(initial)==9
    sources={"paragraph_295":first,**dict(controls())}
    out={"first":first,"following":following,"after_break":later}
    for frame,values in [("declared",initial),("ignore_change_of_verb",following)]:
        actual=[tuple(r["ending"]) for r in values]
        allwords=[w for item in actual for w in item]
        out[frame]={}
        for key,ref in sources.items():
            forecast=pairs(ref[13:])
            assert 13+2*len(forecast)==len(ref)
            analysis=evaluate(forecast,actual[7:],actual)
            analysis["whole_sequence"]=alignment(ref,allwords)
            analysis["same_two_word_neighbors"]=[[j+1,i+1] for j,x in enumerate(actual)
                for i in range(len(ref)-1) if tuple(ref[i:i+2])==x]
            analysis["sensitivity_first_last"]=count(forecast,[(x[0],x[-1]) for x in actual[7:]])
            out[frame][key]=analysis
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("collection",type=Path)
    cli.add_argument("output",type=Path)
    args=cli.parse_args()
    table=score(get(args.collection))
    for view in ("declared","ignore_change_of_verb"):
        for name,v in table[view].items():
            print(view,name,v["pairs"],v["word_slots"],v["whole_sequence"]["n"],
                  v["deletions"]["n"],v["orders"]["intact"],v["after_first"]["intact"])
    args.output.write_text(json.dumps(table,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
