"""Check the second sealed control and the predictions beyond word 570."""
import sys
from collections import Counter
from pathlib import Path
from random import Random
sys.dont_write_bytecode = True

import sample
import plant_local
from learn import HERE, encode, extract
from local import forecast
from test import score


SEED = "06944cb778da8e67fbe3bba612373beb2c68c762e8eb88edd90d1f03df73a068"


def committed(obj):
    import json
    from hashlib import sha256
    blob = (json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':')) + '\n').encode()
    assert sha256(blob).hexdigest() in (HERE/"continuation.md").read_text()


def read(row, rule, offset=0):
    return [w for group in extract(row,rule,570+offset) for w in group]


def assess(pins,rows,model,rules,condition,keys):
    rng = Random(79043)
    phases = []
    between = []
    exact = []
    hits = Counter()
    slots = [0]*5
    for pin in pins:
        row = rows[pin]
        rule = rules[pin][condition]
        phases.append([score(model,read(row,rule,s)) for s in range(95)])
        w = read(row,rule)
        between.append(sum(model.weight(w[j-1], w[j]) for j in (5,10,15,20)))
        if condition == "planted":
            ref = read(row,keys[pin])
            if list(rule)==keys[pin]:
                exact.append(pin)
            hits["full"] += w==ref
            hits["groups"] += sum(w[j:j+5]==ref[j:j+5] for j in range(0,25,5))
            for j,(x,y) in enumerate(zip(w,ref)):
                slots[j%5] += x==y
        model.cache.clear()
    observed = sum(v[0] for v in phases)
    ge = sum(sum(v[rng.randrange(95)] for v in phases)>=observed for _ in range(9999))
    scale = 24*len(pins)*1e6
    res = dict(mean=observed/scale, shifted_mean=sum(map(sum,phases))/(95*scale),
               mean_across_boundaries=sum(between)/(4e6*len(pins)),
               at_least_observed=ge,p=(1+ge)/10000)
    if condition=="planted":
        res.update(correct_keys=len(exact),exact_continuations=hits["full"],
                   exact_groups=hits["groups"],correct_words=sum(slots),correct_by_slot=slots,
                   exact_key_pins=exact)
    return res


def run(folder):
    challenge,key = plant_local.generate(sample,folder,SEED)
    committed(challenge)
    committed(key)
    rules,pool,models = forecast(folder,challenge)
    assert encode(rules)==(HERE/"local-forecast.json").read_bytes()
    out = {}
    for lang,model in models.items():
        pins = [p for p in pool if rules[p]["language"]==lang]
        out[lang] = dict(records=len(pins),by_prefix=Counter(p[:2] for p in pins),
                         original=assess(pins,pool,model,rules,"original",None),
                         planted=assess(pins,challenge,model,rules,"planted",key["keys"]))
    return out


if __name__=="__main__":
    result = encode(run(Path(sys.argv[1])))
    f = HERE/"continuations.json"
    if sys.argv[2:]==["--create"]:
        with f.open("xb") as handle:
            handle.write(result)
    else:
        assert f.read_bytes()==result
    print(result.decode())
