"""Allow an editorial paragraph break or use the primitive scales as addresses."""

from materials import load, documents, save
from prayers import allwords
from language import nearby, packet
from pathlib import Path
import sys


def windows(D, case):
    out = {}
    for k in case["works"]:
        d = D[k]
        w = allwords(d)
        seen = [
            m[i]
            for *edge, evidence in case["connections"]
            for i in [0, 1]
            if edge[i] == k
            for m in evidence
        ]
        turns = [j for j, r in enumerate(d.runs) for _ in r.titles]
        m = case["integer_scale"][k]
        a = turns[min(seen) - 1]
        b = turns[max(seen) - 1]
        assert a + 1 == case["run"][k]
        spans = []
        for j in [a, b]:
            r = d.runs[j]
            start = sum(len(x) for p, x in d.paragraphs.items() if p < r.p)
            spans.append([start + r.a, start + r.b])
        entries = {}
        for (start, stop), tag, offset in [
            (spans[0], "first", 1),
            (spans[1], "last", 1),
            ([len(w), 0], "entire", m),
            (spans[0], "scaled", m),
        ]:
            for side, loc in [(1, stop + offset - 1), (-1, start - offset)]:
                entries[tag + ("/after" if side == 1 else "/before")] = dict(
                    index=loc,
                    near=loc + side if 0 <= loc + side < len(w) else loc - side,
                )
                if 0 <= loc < len(w):
                    entries[tag + ("/after" if side == 1 else "/before")].update(
                        word=w[loc]
                    )
        out[k] = (w, entries)
    return out


def main(src, folder, work):
    D = documents(src, folder)
    case = load("ratios.json")["reserve/main"]["hybrid"]["cases"][0]
    profile = windows(D, case)
    examples = []
    seen = {}
    data = {}
    for i, key in enumerate(profile[case["works"][0]][1]):
        missing = [k for k, (w, e) in profile.items() if "word" not in e[key]]
        if missing:
            data[key] = dict(missing=missing)
            continue
        x = [e[key]["word"] for w, e in profile.values()]
        code = tuple(tuple(v[:3]) for v in x)
        if code in seen:
            data[key] = dict(duplicate=seen[code])
            continue
        seen[code] = key
        near = [w[e[key]["near"]] for w, e in profile.values()]
        if not all(near):
            near = x[::-1]
        shuffle = [x[j - 1] for j in (3, 1, 5, 2, 6, 4)]
        j = i % len(x)
        prose = nearby(D, x[j:] + x[:j], 6)
        data[key] = dict(loci=[q[:-1] for q in x], prose=prose[0][0])
        for kind, r in [
            ("ordered", x),
            ("neighbor", near),
            ("shuffled", shuffle),
            ("prose", prose),
        ]:
            examples.append((key, kind, r))
    save(
        "ratio-read.json",
        dict(cases=data, blind=packet(Path(work), "rread", examples, 234880)),
    )
    print(len(examples), list(seen.values()))


if __name__ == "__main__":
    main(*sys.argv[1:])
