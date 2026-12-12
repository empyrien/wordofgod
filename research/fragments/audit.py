"""Exploratory checks for memorization and an exceptional individual continuation."""
from collections import Counter
from fractions import Fraction
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True

import sample
import plant_local
from learn import HERE, encode, train
from local import extended
from continue_test import read, committed, SEED, score


def audit(folder):
    preds = json.loads((HERE / "local-forecast.json").read_text())
    altered, key = plant_local.generate(sample, folder, SEED)
    committed(altered)
    committed(key)
    models = train(folder)
    actual, perfect, scores, seen = {}, {}, {}, set()
    requested = set()
    for pin,c,w in extended(folder):
        rule = preds[pin]["original"]
        scores[pin] = [score(models[c], read(w,rule,s)) for s in range(95)]
        actual[pin] = tuple(read(altered[pin], key["keys"][pin]))
        perfect[pin] = actual[pin]==tuple(read(altered[pin], preds[pin]["planted"]))
        for j in range(21):
            requested.add(actual[pin][j:j+5])
    assert set(actual)==set(preds)

    # Conservative check across both languages, within eligible training paragraphs.
    full_seen = set()
    openings = {v[:5] for v in actual.values()}
    for pin,_,raw in sample.records(folder):
        if sample.split(pin)!=0:
            continue
        for p in sample.paragraphs(raw):
            t = tuple(sample.normalize(p).split())
            if len(t)<12 or sample.lang(t)=="-":
                continue
            for j in range(len(t)-4):
                chunk = t[j:j+5]
                if chunk in requested:
                    seen.add(chunk)
                if chunk in openings and j+25<=len(t):
                    full_seen.add(t[j:j+25])
    res = {}
    for c in models:
        ids = [pin for pin in actual if preds[pin]["language"]==c]
        fresh = [pin for pin in ids if actual[pin] not in full_seen]
        novel = [pin for pin in ids if all(actual[pin][j:j+5] not in seen for j in range(21))]
        hits = [pin for pin in novel if perfect[pin]]
        champion = min(ids,key=lambda p:(-scores[p][0],p))
        obs = scores[champion][0]
        below = Fraction(1)
        for pin in ids:
            below *= Fraction(sum(z<obs for z in scores[pin]),95)
        res[c] = dict(records=len(ids), absent_full=len(fresh),
                      recovered_absent_full=sum(perfect[pin] for pin in fresh),
                      absent_every_five=len(novel),recovered_absent_every_five=len(hits),
                      distinct_donor_ids=len({key["donors"][pin]["pin"] for pin in ids}),
                      best_original=champion,best_original_mean=obs/(24e6),
                      p_any_at_least_as_high=float(1-below))
        if hits:
            first=min(hits)
            source=key["donors"][first]
            res[c]["first_novel_recovery"]=dict(carrier=first, donor=source["pin"],
                paragraph=source["paragraph"], start_in_paragraph=source["start"]+30,
                first_five=" ".join(actual[first][:5]))
    return res


if __name__=="__main__":
    result = encode(audit(Path(sys.argv[1])))
    f = HERE/"audit.json"
    if sys.argv[2:]==["--create"]:
        with f.open("xb") as out:
            out.write(result)
    else:
        assert result==f.read_bytes()
    print(result.decode())
