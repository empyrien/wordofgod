"""Later name markers outside old windows and an ordinary phrase comparison."""
from collections import defaultdict
from pathlib import Path
import json, sys
from paired_trial import save
from forecast import load_keys
from keys import HERE, train, records, normalize, paragraphs, split, lang, OPENING, encode
from windows import score
from linked import EXAMPLE


def later(folder, book, exclusions):
    counts = exclusions["book"]
    seen = set()
    formula = OPENING.split()
    for pin, _, raw in sorted(records(folder,"BH"), key=lambda r:r[0]):
        if split(pin) == 0:
            continue
        w = normalize(" ".join(paragraphs(raw))).split()
        where = defaultdict(list)
        first = {}
        for i, word in enumerate(w):
            if word in book:
                where[word].append(i)
                first.setdefault(word, i+1)
            if word == formula[0] and w[i:i+4] == formula:
                first.setdefault("circle", i+4)
        blocked = set()
        def code(j):
            if j + 190 > len(w):
                return "-"
            language = lang(w[j:j+95])
            return language if language == lang(w[j+95:j+190]) else "-"
        for j in first.values():
            if code(j) != "-":
                blocked.update(range(j,j+190))
        for name, positions in where.items():
            if len(positions) < 2:
                continue
            counts["repeated"] += 1
            for i in positions[1:]:
                if i+191 > len(w):
                    break
                if not blocked.isdisjoint(range(i,i+191)):
                    continue
                language = code(i+1)
                if language == "-":
                    continue
                pair = (name, tuple(w[i+1:i+191]))
                if pair in seen:
                    counts["duplicate"] += 1
                    break
                seen.add(pair)
                counts["kept"] += 1
                yield "book",pin,name,language,i+1,w[i+1:i+96],w[i+96:i+191]
                break


def concordance(folder, choices):
    """Keep one paragraph coordinate per other record for each selected reading."""
    locations = {tokens:{} for rows in choices.values() for _,_,_,tokens,_,_ in rows}
    for pin,_,raw in records(folder,"BH"):
        for n,p in enumerate(paragraphs(raw),1):
            w = normalize(p).split()
            for j, t in enumerate(zip(w,w[1:],w[2:]),1):
                if t in locations:
                    locations[t].setdefault(pin, (n,j))
    out = {}
    for sample, rows in choices.items():
        hits = []
        rates = {}
        for pin, label, side, tokens, cue, positive in rows:
            sources = sorted(locations[tokens].keys()-{pin})
            if sources:
                hits.append(dict(pin=pin, label=label, side=side, words=tokens, cue=cue,
                    both_positive=positive, records=len(sources),
                    example=[sources[0], *locations[tokens][sources[0]]]))
        for side in ("near","far"):
            rates[side] = {}
            for method in ("total","cue","both_positive"):
                def include(q,p):
                    return method == "total" or (q and (method == "cue" or p))
                all_words = {t for _,_,s,t,q,p in rows if s == side and include(q,p)}
                found = [r for r in hits if r["side"] == side and include(r["cue"],r["both_positive"])]
                rates[side][method] = dict(distinct_triples=len(all_words),
                    attested_triples=len({r["words"] for r in found}),
                    attested_windows=len({(r["pin"],r["label"]) for r in found}),
                    attested_paths=len(found))
        out[sample] = dict(rates=rates, matches=hits)
    return out


def run(folder):
    models = train(folder)
    ks = load_keys()
    choices = dict(first=[],later=[])
    def collect(sample):
        return lambda *args:choices[sample].append(args)
    original, csv, hits = score(folder,ks,models,collect=collect("first"))
    assert (HERE/"pairs.csv").read_bytes() == csv and (HERE/"matches.json").read_bytes() == encode(hits)
    assert json.loads((HERE/"results.json").read_bytes())["windows"] == original
    new, data, matches = score(folder,ks,models,later,collect("later"))
    recurrence = [r for r in matches if r["label"] == "السميع" and " ".join(r["words"]) == EXAMPLE]
    out = dict(book=new["book"], counts=new["exclusions"]["book"], recurrence=recurrence,
               matches=matches, concordance=concordance(folder,choices))
    save("later.csv",data)
    save("later.json",encode(out))
    print(out["book"], "recurrence", recurrence)
    for k,v in out["concordance"].items():
        print(k,v["rates"])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
