"""Post-reveal checks for the two studies. No forecasts are revised."""
from collections import Counter
from itertools import chain
from pathlib import Path
from hashlib import sha256
import sys
sys.dont_write_bytecode=True
from fit import read, encode, HERE
from epithets import samples, group, Model
from sources import records, paragraphs, normalize

LOCKS={"frozen.json":"af61a33c0114f0071bd82f242b89c454dc86c4bdff330344389729c5b6d8e05f",
       "second.json":"8d184ada1734e61606bcb4d03fedfdf43d7962482a326439d49dab1032118c73"}


def audit(folder):
    for file,digest in LOCKS.items():
        assert sha256((HERE/file).read_bytes()).hexdigest()==digest
    first=read("outcomes.json")["truth"]
    second=read("second-results.json")["truth"]
    fc=read("second.json")["forecasts"]
    assert not {r["pin"] for r in first.values()}.intersection(second)
    past={r["pin"] for r in read("../semantics/targets.json").values()}
    assert not past.intersection({r["pin"] for r in first.values()}|set(second))
    train,raw,counts=samples(folder)
    model=Model(train)
    assert counts==read("second.json")["census"]
    sets=Counter(tuple(sorted(r["answer"])) for r in train)
    kept=[k for k,x in second.items() if x["kept"]]
    assert len(kept)==len(set(tuple(sorted(second[k]["answer"])) for k in second))
    end=[]
    for k,_,b in records(folder):
        if k in kept:
            row=second[k]
            w=normalize(paragraphs(b)[row["paragraph"]-1]).split()
            assert w[row["start"]-1:row["start"]+2]==row["answer"]
            if row["start"]+2==len(w):
                end.append(k)
    unseen=[k for k in kept if tuple(sorted(raw[k]["answer"])) not in sets]
    same=sum(set(fc[k]["guesses"]["neutral"])==set(fc[k]["guesses"]["image"]) for k in kept)
    choices=Counter(tuple(sorted(fc[k]["guesses"]["image"])) for k in kept)
    joint=[k for k in kept if fc[k]["guesses"]["joint"]["words"]==second[k]["answer"]]
    assert joint==["BH00026"]
    example="BH00772"
    assert example in unseen and example in end
    a,b,c=second[example]["answer"]
    def pair(x,y):
        return sum(n for t,n in model.by_pair.get((x,y),()))
    evidence=[dict(left=x,right=y,forward=pair(x,y),reverse=pair(y,x))
              for x,y in [(a,b),(a,c),(b,c)]]
    return dict(pair_example=evidence,unchanged_set=same,most_frequent=model.freq.most_common(6),
                image_answers=choices.most_common(),end_only=group(end,raw,fc,model),
                unseen_end=group([k for k in unseen if k in end],raw,fc,model),
                complete=joint,training_occurrences=sum(x["answer"]==second[joint[0]]["answer"] for x in train))


if __name__=="__main__":
    results=audit(Path(sys.argv[1]))
    if "--save" in sys.argv:
        (HERE/"audit.json").write_bytes(encode(results))
    else:
        assert (HERE/"audit.json").read_bytes()==encode(results)
    print(results)
