"""One fixed segmentation by responses, with locations in both modern texts.
Usage: python refrains.py VOLUMES CHECKED.tsv TANZIL_SIMPLE.txt OUTPUT
"""

from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
import re
import sys
import random
import numpy as np
from sentences import (
    clean,
    tag,
    get,
    normalize,
    stable,
    save,
    as_letters,
    vector,
    value,
)
from materials import cache, family, holm
from structures import reference, stats
from circle_text import cleanq
from kawthar import FULL

POEM = "BH01447"
SHORT = "BH11879"
IDS = {POEM: "342990526", SHORT: "939880421"}
RESP = re.compile(r"(?<!\S)ف?سبحان (من خلق فسوي|ربي الاعلي|ربك الاعلي)(?!\S)")
CLASS = {"من خلق فسوي": "A", "ربي الاعلي": "B", "ربك الاعلي": "K"}


def volumes(folder, fetch=False):
    sections = get(folder, "additional-tablets-bahaullah", fetch)[1][0][0]
    out = {}
    for k, anchor in IDS.items():
        (s,) = [
            e
            for e in sections
            if e.get("class") == "xc dd"
            and e[0].find(f".//{{*}}a[@id='{anchor}']") is not None
        ]
        out[k] = [
            (p.find("./{*}a[@class='sf']").get("id"), normalize(clean(p)))
            for p in s[0].iter()
            if tag(p) == "p"
        ]
    return out


def load_sources(folder, path):
    data = volumes(folder)
    inv = defaultdict(list)
    others = defaultdict(list)
    for k, g in groupby(cache(path), lambda r: r[0]):
        a = [(n, t) for _, n, t in g]
        if k in IDS:
            inv[k] = a
        if not any("سبحان" in t for _, t in a):
            continue
        text = " ".join(t for _, t in a)
        if "سبحان من خلق فسوي" not in text and "سبحان ربي الاعلي" not in text:
            continue
        for m in RESP.finditer(text):
            kind = CLASS[m[1]]
            if kind == "K":
                continue
            # A response split across a paragraph is counted only once.
            npos = len(text[: m.start()].split())
            start = 0
            for n, t in a:
                nw = len(t.split())
                if start + nw > npos:
                    others[family(k)].append(
                        [k, n, npos - start + 1, kind, m[0].startswith("ف")]
                    )
                    break
                start += nw
    counts = Counter()
    for loc in others.values():
        # "Both" requires the two phrases together in some single record.
        c = defaultdict(Counter)
        for k, n, j, letter, prefix in loc:
            c[k][letter] += 1
        for a, b, key in [
            (1, 0, "A"),
            (0, 1, "B"),
            (1, 1, "both"),
            (2, 2, "both_recur"),
        ]:
            if any(row["A"] >= a and row["B"] >= b for row in c.values()):
                counts[key] += 1
    return {"PI": inv, "BRL": data}, dict(counts=counts, where=others)


def split(rows):
    # First paragraph is always the heading. Index after whitespace normalization.
    words = []
    refs = []
    for n, t in rows[1:]:
        for i, w in enumerate(t.split(), 1):
            words.append(w)
            refs.append((n, i))
    text = " ".join(words)
    matches = list(RESP.finditer(text))
    assert text.count("سبحان") == len(matches) and text[matches[-1].end() :] == ""
    pairs = []
    j = 0
    for m in matches:
        i = len(text[: m.start()].split())
        end = i + len(m[0].split())
        assert words[i:end] == m[0].split() and j < i
        pairs.append(
            (
                words[j:i],
                CLASS[m[1]],
                words[i:end],
                (refs[j], refs[i - 1], refs[i], refs[end - 1]),
            )
        )
        j = end
    assert j == len(words)
    return pairs


def vector_of(words):
    return vector(as_letters(" ".join(words), "written"))


def arithmetic(pairs):
    d = np.array([vector_of(p[0]) for p in pairs], dtype=np.int64)
    f = np.array([vector_of(p[2]) for p in pairs], dtype=np.int64)
    seq = "".join(p[1] for p in pairs)
    end = len(pairs) // 2 * 2
    left = np.arange(0, end, 2)
    out = {
        "comparisons": [[int(i + 1), int(i + 2), seq[i : i + 2]] for i in left],
        "trailing": end + 1 if end < len(pairs) else None,
    }
    for name, keys in reference():
        b = np.asarray(keys, dtype=np.int64) @ d.T
        s = b + np.asarray(keys, dtype=np.int64) @ f.T
        sums = b[:, left] + b[:, left + 1]
        x, y = np.triu_indices(len(left), 1)
        res = {
            "body": stats((b[:, left] == b[:, left + 1]).sum(1)),
            "whole": stats((s[:, left] == s[:, left + 1]).sum(1)),
            "pair": stats((sums[:, x] == sums[:, y]).sum(1)),
        }
        out[name] = res
        if name == "matched":
            out["sums"] = sums[0].tolist()
            out["same_response_indices"] = [
                i + 1 for i, x in enumerate(out["comparisons"]) if x[-1][0] == x[-1][1]
            ]
            out["adjusted"] = holm({k: v["p"] for k, v in res.items()})
            out["hits"] = {
                "body": (left[b[0, left] == b[0, left + 1]] + 1).tolist(),
                "whole": (left[s[0, left] == s[0, left + 1]] + 1).tolist(),
                "pair": [
                    [int(left[i] + 1), int(left[j] + 1)]
                    for i, j in zip(x, y)
                    if sums[0, i] == sums[0, j]
                ],
            }
    return out


def streams(pairs, heading):
    """Compare all consecutive substrings with whole consecutive words elsewhere.
    Source includes the heading, every subject and each response.
    """
    bodies = [x[0] for x in pairs]
    seq = "".join(x[1] for x in pairs)
    numbers = list(range(1, len(seq) + 1))
    lanes = {"all": numbers, "odd": numbers[::2], "even": numbers[1::2]}
    for label in "AB":
        lanes[label] = [i for i in numbers if seq[i - 1] == label]
    src = [(0, w) for w in heading.split()] + [
        (i, w) for i, (b, _, r, _) in enumerate(pairs, 1) for w in b + r
    ]
    targets = defaultdict(list)
    for i in range(len(src)):
        s = ""
        for j in range(i, len(src)):
            s += src[j][1]
            if len(s) > len(numbers):
                break
            if j - i >= 2 and len(s) >= 14 and len(set(s)) >= 7:
                targets[s].append((i + 1, j + 1, src[i][0], src[j][0]))
    results = {}
    for name, lane in lanes.items():
        for rule in (0, -1):
            letters = "".join(bodies[i - 1][rule][rule] for i in lane)
            hits = []
            for a in range(len(lane)):
                for b in range(a + 14, len(lane) + 1):
                    for i, j, start, stop in targets.get(letters[a:b], ()):
                        if not any(start <= k <= stop for k in lane[a:b]):
                            hits.append(
                                {
                                    "contributing": lane[a:b],
                                    "target_word_range": [i, j],
                                    "target_bodies": [start, stop],
                                }
                            )
            results[name + ("_first" if rule == 0 else "_last")] = {
                "letters": letters,
                "positions": lane,
                "hits": hits,
            }
    return {"target_types": len(targets), "rules": results}


def tanzil(path):
    lines = [
        t for t in Path(path).read_text(encoding="utf8").splitlines() if t[:1].isdigit()
    ]
    assert len(lines) == 6236 and stable("\n".join(lines)) == FULL
    chapters = defaultdict(list)
    for t in lines:
        c, j, raw = t.split("|")
        assert int(j) == len(chapters[int(c)]) + 1
        chapters[int(c)].append(cleanq(raw).split()[-1])
    assert len(chapters[87]) == 19
    return chapters


def lcs(seq, target):
    # Hunt-Szymanski length using target occurrence positions in descending order.
    from bisect import bisect_left

    tails = []
    for v in seq:
        for j in target.get(v, ()):
            i = bisect_left(tails, j)
            if i == len(tails):
                tails.append(j)
            else:
                tails[i] = j
    return len(tails)


def index(s):
    loc = defaultdict(list)
    for j in reversed(range(len(s))):
        loc[s[j]].append(j)
    return dict(loc)


def endings(pairs, q, short, n=19999):
    target = q[87][2:]
    a, z = index(target), index(target[::-1])
    use = [i for i, (_, k, _, _) in enumerate(pairs) if k != "K"]
    words = [pairs[i][0] for i in use]
    seq = [[w[-1] for w in words]]
    if short:
        seq.append([w[-2] if w[-1] == "قولي" else w[-1] for w in words])
    groups = defaultdict(list)
    for j, i in enumerate(use):
        groups[pairs[i][1]].append(j)

    def score(perm):
        return max(lcs([s[i] for i in perm], t) for s in seq for t in (a, z))

    observed = score(range(len(words)))
    rng = random.Random(184702 if short else 184701)
    trials = [observed]
    for _ in range(n):
        perm = list(range(len(words)))
        for g in groups.values():
            v = g.copy()
            rng.shuffle(v)
            for i, j in zip(g, v):
                perm[i] = j
        trials.append(score(perm))
    blocks = []
    for c, t in q.items():
        for j in range(len(t) - 16):
            w = t[j : j + 17]
            if sum(x.endswith(("ا", "ي")) for x in w) < 12:
                continue
            blocks.append((c, j + 1, w))
    out = {
        "score": stats(np.array(trials)),
        "raw_positions": [i + 1 for i in use],
        "rules": [],
    }
    assert any((c, j) == (87, 3) for c, j, _ in blocks)
    for s in seq:

        def shared(t):
            return sum((Counter(s) & Counter(t)).values())

        v = [shared(t) for _, _, t in blocks]
        out["rules"].append(
            dict(
                endings=s,
                forward=lcs(s, a),
                reverse=lcs(s, z),
                all19=shared(q[87]),
                after2=shared(target),
                matches=[
                    [i + 1, j + 1]
                    for i, e in zip(use, s)
                    for j, x in enumerate(q[87])
                    if e == x
                ],
                rhyme_windows=len(v),
                at_least=sum(b >= shared(target) for b in v),
                histogram=dict(sorted(Counter(v).items())),
            )
        )
    return out


def run(folder, path, tz):
    q = tanzil(tz)
    sources, others = load_sources(folder, path)
    result = {"inventory": others, "sources": {}}
    for src, data in sources.items():
        examples = {}
        for k in IDS:
            raw = data[k]
            pairs = split(raw)
            seq = "".join(p[1] for p in pairs)
            groups = defaultdict(str)
            for b, c, r, loc in pairs:
                groups[loc[-1][0]] += c
            obj = dict(
                paragraphs=len(raw),
                sequence=seq,
                counts=Counter(seq),
                by_response_paragraph=groups,
                same=[i + 1 for i in range(1, len(seq)) if seq[i] == seq[i - 1]],
                units=[
                    dict(
                        start=pos[0],
                        end=pos[1],
                        reply=pos[2:],
                        n=len(b),
                        final=b[-1],
                        initial_letter=b[0][0],
                        body_hash=stable(" ".join(b)),
                        value=value(vector_of(b)),
                        response_value=value(vector_of(r)),
                    )
                    for b, c, r, pos in pairs
                ],
            )
            if k == POEM:
                obj.update(
                    arithmetic=arithmetic(pairs), streams=streams(pairs, raw[0][1])
                )
            obj["order"] = endings(pairs, q, k == SHORT)
            examples[k] = obj
        result["sources"][src] = {
            "examples": examples,
            "order_adjusted": holm(
                {k: o["order"]["score"]["p"] for k, o in examples.items()}
            ),
        }
    return result


if __name__ == "__main__":
    f, path, tz, dest = map(Path, sys.argv[1:])
    save(dest / "refrains.json", run(f, path, tz))
