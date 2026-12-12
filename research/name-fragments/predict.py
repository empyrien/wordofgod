"""Forecast one ordered set of positions per calibration condition."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
from itertools import combinations
from hashlib import sha256
import json
from model import HERE,encode,abjad,train,shape

PATTERNS = {k:[p for p in combinations(range(19),k) if all(b>a+1 for a,b in zip(p,p[1:]))] for k in (3,4)}
MODES = ("sum","distinct","three_letters","inventory")


def predict(challenge,models):
    results={}
    for pin,d in sorted(challenge.items()):
        w=d["words"]
        assert len(w)==19
        model=models[d["lang"]]
        val=abjad(d["name"])
        pool={mode:[] for mode in MODES}
        for p in PATTERNS[3]:
            x,y,z=(w[i] for i in p)
            s=x+y+z
            if not shape(len(s),3) or abjad(s)!=val:
                continue
            neg=-model.weight(x,y)-model.weight(y,z)
            hit=(neg,p)
            pool["sum"].append(hit)
            if len(set(s))!=len(s):continue
            pool["distinct"].append(hit)
            if set(d["partial"])<=set(s):
                pool["three_letters"].append(hit)
            if sorted(s)==sorted(d["full"]):
                pool["inventory"].append(hit)
        results[pin]={}
        for mode,rows in pool.items():
            best,p=min(rows)
            results[pin][mode]=dict(path=p, possibilities=len(rows),ties=sum(n==best for n,_ in rows))
    return results


def committed(data):
    assert sha256(data).hexdigest() in (HERE/"protocol.md").read_text()


if __name__=="__main__":
    blob=Path(sys.argv[2]).read_bytes()
    committed(blob)
    out=predict(json.loads(blob),train(Path(sys.argv[1])))
    with (HERE/"predictions.json").open("xb") as dest:
        dest.write(encode(out))
    print(len(out),"cases, four predictions each")
