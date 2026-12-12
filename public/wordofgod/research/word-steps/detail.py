"""Exploratory breakdown of the remapping null by language, spelling and repeated letters."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from inputs import HERE, abjad, encode, train
from counts import FOLD
from check import cohorts, permutations


def decimal(word,once):
    # Sensitivity convention only. Keep the original token for pair scoring.
    x = word.replace("ٴ","ء").translate(FOLD)
    if once:
        x = "".join(dict.fromkeys(x))
    value = abjad(x)
    return 1+(value-1)%10 if value else None


def panel(w,steps,model,maps):
    cache = [[None]*11 for _ in w]
    results = []
    for mapping in maps:
        i = n = total = 0
        for _ in range(24):
            d = mapping[steps[i]]
            if d>1:
                if cache[i][d] is None:
                    cache[i][d] = model.weight(w[i],w[i+d])
                total += cache[i][d]
                n += 1
            i += d
        results.append(round(total/n) if n else 0)
    return results


def assess(folder):
    models = train(folder)
    sets,_ = cohorts(folder)
    maps = permutations()
    reports = []
    for length,rows in sets.items():
        sums = defaultdict(lambda:[0]*len(maps))
        count = Counter()
        for pin in sorted(rows):
            c,w = rows[pin]
            strict = all(map(abjad,w))
            for once in (False,True):
                steps = [decimal(x,once) for x in w]
                if not all(steps):
                    continue
                scores = panel(w,steps,models[c],maps)
                for spelling in (("existing","high_hamza_as_one") if strict else ("high_hamza_as_one",)):
                    key = (c,spelling,once)
                    sums[key] = [x+y for x,y in zip(sums[key],scores)]
                    count[key] += 1
            models[c].cache.clear()
        for key,v in sorted(sums.items()):
            c,spelling,once = key
            n = count[key]
            reports.append(dict(length=length,language=c,spelling=spelling,distinct_letters=once,n=n,
                mean=v[0]/(n*1e6),reference=sum(v[1:])/(n*999e6),
                p=sum(z>=v[0] for z in v)/1000))
    return reports


if __name__=="__main__":
    result = assess(Path(sys.argv[1]))
    out = HERE/"detail.json"
    if sys.argv[2:]==["--create"]:
        with out.open("xb") as stream:
            stream.write(encode(result))
    else:
        assert out.read_bytes()==encode(result)
    for d in result:
        print(*(d[k] for k in ("length","language","spelling","distinct_letters","n","p")))
