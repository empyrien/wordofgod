"""Keep only intervals with independently located ends and beginnings."""

from collections import Counter
import sys
from editions import align, words, index, typed, present
from materials import load, save, documents
from recover import groups

A = "BH00777"
B = "BH04548"


def omission(D, pin, rec, mode):
    x, y, _, _, _, _, _, _, i, j = pin
    kept = []
    removed = []
    for k, loc in [(x, i), (y, j)]:
        q = D[k].paragraphs[min(D[k].paragraphs)]
        initial = tuple(v[0] for v in q)
        h = (
            len(q)
            if len(q) <= 12 and (initial[0] == "هو" or initial[0].startswith("بسم"))
            else 0
        )
        if mode == "formula" and initial[:4] == ("هو", "الله", "الاقدس", "الاعلي"):
            h = max(h, 4)
        kept.append(loc > h)
        removed.append([h, sum(map(len, initial[:h]))])
    if not all(kept):
        return None
    return [a - b for a, b in zip(rec, removed[1])]


def info(D, data, mode):
    stat = Counter()
    hits = []
    for pin, rec, *_ in data:
        s = omission(D, pin, rec, mode)
        if s is None:
            stat["removed"] += 1
            continue
        stat["assessed"] += 1
        if s != rec:
            stat["changed"] += 1
        for v, t in enumerate(["words", "letters"]):
            if s[v] == pin[7]:
                stat[t] += 1
                hits.append([pin, rec, s, t])
    return dict(stats=stat, hits=hits)


def main(src, folder, editions):
    D = documents(src, folder)
    raw = load("edition-intervals.json.gz")
    out = {}
    trace = {}
    for code, parts in groups()[0].items():
        pins = {k for r in parts for k in r}
        removed = {}
        for v in code.split("-"):
            z = typed(editions, v)
            ix = index(z)
            where = {}
            for k in sorted(pins):
                text = words(D[k])
                m, _ = align(text, z, ix)
                where[k] = (m.get(0), m.get(len(text) - 1))
            removed[v] = {}
            for r in parts:
                for x, y in zip(r, r[1:]):
                    a, b = where[x][1], where[y][0]
                    if a is None or b is None or a >= b:
                        continue
                    removed[v][x + "-" + y] = [
                        a + 1,
                        b + 1,
                        b - a - 1,
                        sum(map(len, z[a + 1 : b])),
                    ]
        body = []
        for pin, rec, *rows in raw[code]:
            key = "-".join(pin[:2])
            changed = []
            for v, item in zip(code.split("-"), rows):
                p = removed[v].get(key)
                if not item or not p:
                    changed.append(None)
                    continue
                assert item[0] <= p[0] < p[1] <= item[1]
                changed.append([*item[:2], item[2] - p[2], item[3] - p[3]])
            body.append([pin, rec, *changed])
        trace[code] = dict(excluded=removed, intervals=body)
        out[code] = dict(
            summary=dict(present(body)),
            no_heading=info(D, body, "paragraph"),
            no_formula=info(D, body, "formula"),
        )
        print(
            code,
            len(body),
            out[code]["summary"]["words"]["counts"],
            out[code]["no_heading"]["stats"],
            flush=True,
        )
    save("body-intervals.json.gz", trace)
    span = [t[3] for t in load("witnesses-traces.json.gz")["volumes"]["19"]]
    r = span[span.index(A) - 2 : span.index(A) + 4]
    base = load("spacing-traces.json.gz")
    order = load("recover.json")["19-32"]["all"]
    out["follow"] = [
        dict(
            pair=[k, v],
            spelling=order["spelling"]["links"].get(k),
            number=order["number"]["links"].get(k),
            **{
                u: dict(
                    next=b["steps"].get(k), evidence=b["witnesses"].get(k + "-" + v, [])
                )
                for u in ("words", "letters")
                if (b := base["19-32/" + u])
            },
        )
        for k, v in zip(r, r[1:])
    ]
    save("body.json", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
