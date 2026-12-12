"""Rebuild the blind control, score locked rules, and export word coordinates."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random
import json
import sys
sys.dont_write_bytecode = True
import inputs
from inputs import HERE, RULES, OFFSET, abjad, distance, trace, lang, train, sources, encode
from generator import generate
from forecast import design

SEED = 8243292737510809746836323020802778933376447212667473003328359596859437263326


def committed(x):
    blob = (json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",",":"))+"\n").encode()
    assert sha256(blob).hexdigest() in (HERE/"protocol.md").read_text()


def comparisons(pin, w, path, model, label, rule):
    # Shuffle only the order of the steps. The last word never changes.
    gaps = [b-a for a,b in zip(path,path[1:])]
    n = sum(d>1 for d in gaps)
    observed_all = sum(model.weight(w[a],w[b]) for a,b in zip(path,path[1:]))
    rng = Random(f"step-v1/{label}/{rule}/{pin}")
    panel = []
    for j in range(100):
        ds = gaps.copy()
        if j:
            rng.shuffle(ds)
        a = path[0]
        z = 0
        for d in ds:
            if d>1:
                z += model.weight(w[a],w[a+d])
            a += d
        assert a == path[-1]
        panel.append(round(z/n) if n else 0)
    return panel,n,observed_all/len(gaps)


def analyze(cases):
    rng = Random(66371)
    sums = [0]*9999
    maxima = [-7000000]*9999
    rows = sorted(cases)
    by_language = Counter()
    obs = ref = nonadjacent = steps = all_joins = 0
    champion = min(rows,key=lambda x:(-x[2][0],x[0]))
    for pin,c,panel,n,total,v in rows:
        by_language[c] += 1
        obs += panel[0]
        ref += sum(panel[1:])/99
        nonadjacent += n
        steps += total
        all_joins += v
        draw = rng.choices(panel, k=9999)
        sums = [a+b for a,b in zip(sums,draw)]
        maxima = [max(a,b) for a,b in zip(maxima,draw)]
    scale = 1e6*len(rows)
    top = champion[2][0]
    return dict(scored=len(rows),languages=dict(by_language),steps=steps,
                nonadjacent=nonadjacent,mean=obs/scale,shuffled_mean=ref/scale,
                with_neighbors=all_joins/scale,
                mean_p=(1+sum(z>=obs for z in sums))/10000,
                best_record=champion[0],best_score=top/1e6,
                maximum_p=(1+sum(z>=top for z in maxima))/10000)


def validate(folder):
    challenge,key = generate(inputs,folder,SEED)
    committed(challenge)
    committed(key)
    models = train(folder)
    decisions = design(folder,challenge,models)
    assert encode(decisions)==(HERE/"choices.json").read_bytes()
    print("Commitments and forecasts verified",flush=True)

    groups = defaultdict(list)
    counts = defaultdict(Counter)
    truth = defaultdict(Counter)
    example = None
    coords = ["pin,condition,language,base,start,selected,nonadjacent,score,score_including_neighbors,positions"]
    def add(pin,c,w,p,rule,label,base,start,offset=0):
        group = (pin[:2],label,rule)
        counts[group]["attempted"] += 1
        counts[group]["complete"] += int(len(p)==(13 if label=="interior" else 25))
        score = all_score = n = ""
        if len(p)>=5:
            panel,n,v = comparisons(pin,w,p,models[c],label,rule)
            groups[group].append((pin,c,panel,n,len(p)-1,v))
            score,all_score = panel[0],round(v)
        positions = " ".join(str(j+1+offset) for j in p)
        coords.append(f"{pin},{label},{c},{base},{start+1+offset},{len(p)},{n},{score},{all_score},{positions}")

    for pin,w in sources(folder):
        c = lang(w[:475])
        if c!="-":
            for base in RULES:
                path = trace(w,base)
                add(pin,c,w,path,base,"opening",base,0)
                if base==10 and pin.startswith("BH") and len(path)==25 and (not example or example["pin"]>pin):
                    example = dict(pin=pin, words=[dict(position=i+1,word=w[i],value=abjad(w[i]),
                                    jump=distance(w[i],base)) for i in path[:6]])
        if pin in decisions:
            pick = decisions[pin]
            c = pick["language"]
            seg = w[OFFSET:OFFSET+475]
            base,start = (pick["original"][x] for x in ("base","start"))
            a = start
            while a < 228:
                a += distance(seg[a],base)
            p = trace(seg,base,a,13)
            assert len(p)==13 and p[0]>=228 and p[-1]<475
            add(pin,c,seg,p,"choice","interior",base,start,OFFSET)

            altered = challenge[pin]
            k = key["keys"][pin]
            real = trace(altered,k["base"],k["start"])
            guess = pick["planted"]
            pred = trace(altered,guess["base"],guess["start"])
            assert len(pred)==len(real)==25
            x = [altered[i] for i in pred]
            y = [altered[i] for i in real]
            for group in ("all",c,str(k["base"]),pin[:2]):
                info = truth[group]
                info["cases"] += 1
                info["base"] += guess["base"] == k["base"]
                info["base_and_start"] += (guess["base"],guess["start"]) == (k["base"],k["start"])
                info["full_words"] += x==y
                info["last_13_words"] += x[12:]==y[12:]
                info["last_13_positions"] += pred[12:]==real[12:]
            add(pin,c,altered,real,"key","control",k["base"],k["start"],OFFSET)
        for model in models.values():
            model.cache.clear()
    results = dict(benchmark=truth,example=example,tests=[],control_check=[])
    for group in sorted(counts):
        author,label,rule = group
        entry = dict(author=author,condition=label,rule=rule,**counts[group])
        if groups[group]:
            entry.update(analyze(groups[group]))
        if label=="control":
            results["control_check"].append(entry)
        else:
            results["tests"].append(entry)
        print(author,label,rule,entry.get("scored"),entry.get("mean_p"),entry.get("maximum_p"),flush=True)
    assert len(results["tests"])==14
    return {"results.json":encode(results),"paths.csv":("\n".join(coords)+"\n").encode()}


if __name__=="__main__":
    for name,data in validate(Path(sys.argv[1])).items():
        out = HERE/name
        if sys.argv[2:]==["--create"]:
            with out.open("xb") as stream:
                stream.write(data)
        else:
            assert out.read_bytes()==data
        print(name,sha256(data).hexdigest())
