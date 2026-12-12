"""Rebuild the blind challenge, check the forecasts and score the answer paths."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import generator
import model
from model import HERE,train,encode,records,paragraphs,normalize,split
from forecast_names import predict,committed,MODES

SEED=77381339182026856872843416084854047320766356059403987143303675978334836747159


def score(folder):
    cases,key=generator.generate(model,folder,SEED)
    for item in (cases,key):
        committed(generator.encode(item))
    preds=predict(cases,train(folder))
    assert encode(preds)==(HERE/"predictions.json").read_bytes()
    stats=defaultdict(lambda:defaultdict(Counter))
    truth={}
    for pin,d in cases.items():
        gold=key["keys"][pin]
        p=tuple(gold["positions"])
        words=tuple(d["words"][i] for i in p)
        assert split(gold["carrier"])==2 and split(gold["donor"])==1
        assert "".join(sorted("".join(words)))==d["full"]
        truth[pin]=words
    # Measure how many planted triples had even occurred in the pair-training paragraphs.
    known=set()
    requested=set(truth.values())
    for pin,_,raw in records(folder):
        if split(pin)!=0:continue
        for q in paragraphs(raw):
            w=tuple(normalize(q).split())
            if len(w)<12 or model.lang(w)=="-":continue
            for i in range(len(w)-2):
                t=w[i:i+3]
                if t in requested:known.add(t)
    for pin,d in cases.items():
        gold=key["keys"][pin]
        for mode,item in preds[pin].items():
            q=item["path"]
            words=tuple(d["words"][i] for i in q)
            for cohort in ("all",d["lang"],"seen" if truth[pin] in known else "unseen"):
                r=stats[cohort][mode]
                r["cases"]+=1
                r["first_word"]+=words[0]==truth[pin][0]
                r["words"]+=words==truth[pin]
                r["positions"]+=list(q)==gold["positions"]
                r["unique_path"]+=item["possibilities"]==1
                r["top_tie"]+=item["ties"]>1
                r["candidate_paths"]+=item["possibilities"]
    return dict(stats=stats,answers=key["keys"])


if __name__=="__main__":
    result=score(Path(sys.argv[1]))
    print(encode(result["stats"]["all"]).decode())
    dest=HERE/"calibration.json"
    if sys.argv[2:]==["--create"]:
        with dest.open("xb") as f:f.write(encode(result))
    else:
        assert dest.read_bytes()==encode(result)
