"""Read 95 words with one frozen cue per case. No looking up donor triples."""
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import json
import sys
sys.dont_write_bytecode=True
from model import HERE,train,abjad,shape,encode
from forecast_names import MODES


def committed(blob):
    assert sha256(blob).hexdigest() in (HERE/"wide.md").read_text()


def forecast(challenge,models):
    src=json.loads((HERE/"source.json").read_bytes())["bags"]["3"]
    results={}
    for case,d in sorted(challenge.items()):
        w=d["words"]
        assert len(w)==95
        value=abjad(d["name"])
        model=models[d["lang"]]
        pools={m:[] for m in MODES+("from_BB",)}
        positions=defaultdict(list)
        vals=list(map(abjad,w))
        for i,v in enumerate(vals):
            if v:positions[v].append(i)
        for i,a in enumerate(vals):
            if not a or a>=value:continue
            for j in range(i+2,len(w)-2):
                b=vals[j]
                if not b or a+b>=value:continue
                for z in positions.get(value-a-b,()):
                    if z<j+2:continue
                    flat=w[i]+w[j]+w[z]
                    if not shape(len(flat),3):continue
                    pair=model.weight(w[i],w[j])+model.weight(w[j],w[z])
                    hit=(-pair,(i,j,z))
                    pools["sum"].append(hit)
                    if len(set(flat))!=len(flat):continue
                    pools["distinct"].append(hit)
                    bag="".join(sorted(flat))
                    if set(d["partial"])<=set(flat):pools["three_letters"].append(hit)
                    if bag==d["full"]:pools["inventory"].append(hit)
                    if bag in src:pools["from_BB"].append(hit)
        results[case]={}
        for mode,candidates in pools.items():
            best,path=min(candidates) if candidates else (None,None)
            distinct={tuple(w[i] for i in p) for score,p in candidates}
            results[case][mode]=dict(path=path,paths=len(candidates),readings=len(distinct),
                                     top_ties=sum(s==best for s,p in candidates))
    return results


if __name__=="__main__":
    blob=Path(sys.argv[2]).read_bytes()
    committed(blob)
    forecasts=forecast(json.loads(blob),train(Path(sys.argv[1])))
    with (HERE/"wide-predictions.json").open("xb") as dest:
        dest.write(encode(forecasts))
    print(len(forecasts),"calibration cases")
