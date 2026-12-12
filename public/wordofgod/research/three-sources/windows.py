"""Compare fixed near and far windows within the same inventory number."""
from collections import Counter, defaultdict
import csv
import io
from random import Random
from forecast import find
from keys import records, paragraphs, normalize, lang, split, OPENING

SCREENS = ("total", "cue", "both_positive", "ordered")


def windows(folder, book, exclusions):
    seen = set()
    formula = OPENING.split()
    for pin, _, raw in sorted(records(folder, "BH"), key=lambda x: x[0]):
        if split(pin) == 0:
            continue
        words = normalize(" ".join(paragraphs(raw))).split()
        starts = {}
        for i, w in enumerate(words):
            if w in book:
                starts.setdefault(w, i + 1)
            if w == formula[0] and words[i:i+4] == formula:
                starts.setdefault("circle", i + 4)
        for name, j in starts.items():
            group = "circle" if name == "circle" else "book"
            counts = exclusions[group]
            counts["first"] += 1
            if j + 190 > len(words):
                counts["short"] += 1
                continue
            near, far = words[j:j+95], words[j+95:j+190]
            language = lang(near)
            if language == "-" or lang(far) != language:
                counts["language"] += 1
                continue
            marker = (name, tuple(near), tuple(far))
            if marker in seen:
                counts["duplicate"] += 1
                continue
            seen.add(marker)
            counts["kept"] += 1
            yield group, pin, name, language, j, near, far


def test(rows, field):
    if not rows:
        return {"status": "untested"}
    delta = Counter()
    near = far = both = 0
    for row in rows:
        a, b = row["near_"+field] > 0, row["far_"+field] > 0
        near += a
        far += b
        both += a and b
        delta[row["pin"]] += a - b
    weights = [abs(v) for _, v in sorted(delta.items()) if v]
    observed = near - far
    if len(weights) <= 18:
        dist = Counter({0: 1})
        for v in weights:
            updated = Counter()
            for d, n in dist.items():
                updated[d+v] += n
                updated[d-v] += n
            dist = updated
        tail = sum(n for d, n in dist.items() if d >= observed)
        draws = 2 ** len(weights)
        p = tail / draws
    else:
        rng = Random(104971)
        draws = 9999
        tail = sum(sum(v if rng.getrandbits(1) else -v for v in weights) >= observed
                   for _ in range(draws))
        p = (tail + 1) / (draws + 1)
    return dict(near=near, far=far, both=both, nonzero_records=len(weights),
                difference=observed, tail=tail, assignments=draws, p=p)


def stats(rows):
    result = dict(pairs=len(rows), records=len({r["pin"] for r in rows}),
                  by_language=Counter(r["language"] for r in rows),
                  by_label=Counter(r["label"] for r in rows))
    for field in SCREENS:
        result[field] = dict(paths={s:sum(r[s+"_"+field] for r in rows) for s in ("near","far")})
        if field in ("cue", "both_positive"):
            result[field].update(test(rows, field))
        else:
            for s in ("near", "far"):
                result[field][s] = sum(r[s+"_"+field] > 0 for r in rows)
    return result


def score(folder, ks, models, sampler=windows, collect=None):
    book = ks.keys() - {"table", "circle"}
    exclusions = {"book":Counter(), "circle":Counter()}
    rows, matches = [], []
    for group, pin, name, code, start, near, far in sampler(folder, book, exclusions):
        row = dict(series=group, pin=pin, label=name, language=code,
                   near_start=start+1, far_start=start+96)
        for side, w in (("near", near), ("far", far)):
            counts = Counter()
            for _, path, cue, positive, ordered in find(w, ks[name], models[code]):
                if collect is not None and group == "book":
                    collect(pin, name, side, tuple(w[i] for i in path), cue, positive)
                counts["total"] += 1
                counts["cue"] += cue
                counts["both_positive"] += cue and positive
                counts["ordered"] += ordered
                if cue:
                    matches.append(dict(pin=pin, label=name, side=side, language=code,
                        positions=[row[side+"_start"]+i for i in path],
                        words=[w[i] for i in path], both_positive=positive, ordered=ordered))
            row.update({side+"_"+f:counts[f] for f in SCREENS})
        rows.append(row)
    data = io.StringIO()
    headers = ["series","pin","label","language","near_start","far_start"] + [
        s+"_"+f for s in ("near","far") for f in SCREENS]
    writer = csv.DictWriter(data, fieldnames=headers, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    results = {g:stats([r for r in rows if r["series"] == g]) for g in exclusions}
    results["exclusions"] = exclusions
    return results, data.getvalue().encode(), matches
