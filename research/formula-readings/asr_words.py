"""Replay the two rules for the letter expositions of Q108 and Q103.

python3 -B asr_words.py RAW QURAN SIMPLE OUT PRIVATE
The frozen forms and two independent editorial annotations are data, not regenerated interpretations.
"""

import csv
import math
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from random import Random

from four_operations import NAME
from moon_limits import source
from numeral_advice import alphabet, records, write

D = Path(__file__).resolve().parent / "data"
BLANK = "-"
SEED = 108103


def read(f):
    with (D / (f + ".csv")).open(encoding="utf8", newline="") as h:
        return list(csv.DictReader(h))


def base(ch):
    return ch.translate(str.maketrans("أإآٱ", "اااا"))


def maps():
    seq = read("source-gloss-proposals")
    assert [int(r["source_position"]) for r in seq] == list(range(1, 44))
    blocks = defaultdict(list)
    for r in seq:
        blocks[r["initial"]].append(r["proposal"])
    modes = {c: Counter(t for t in arr if t != BLANK).most_common(1) for c, arr in blocks.items()}
    return dict(blocks), {c: res[0][0] for c, res in modes.items() if res}


def predict(letters):
    blocks, modes = maps()
    count = Counter()
    for ch in letters:
        k = count[ch]
        count[ch] += 1
        seq = blocks.get(ch, [])
        yield k + 1, k < len(seq), seq[k] if k < len(seq) else BLANK, modes.get(ch, BLANK)


def write_source_audit(raw, q, s, o):
    """Check that each nonblank string belongs to the named paragraph in BB00007.
    This tests spelling only. The head assignments themselves require a human collation.
    """
    text = source(q, s)
    rows = []
    for schema, corpus in text.items():
        for sura in [108, 103]:
            plain = base("".join(w for n in (1, 2, 3) for w in corpus[sura, n]))
            reference = (
                "".join(r["initial"] for r in read("source-gloss-proposals"))
                if sura == 108
                else "".join(r["letter"] for r in read("asr-markup"))
            )
            assert (schema == "simple") == (plain == reference)
            first = next((i for i, (x, y) in enumerate(zip(plain, reference), 1) if x != y), "")
            rows.append([schema, sura, len(plain), len(reference), int(plain == reference), first])
    write(
        o,
        "asr-orthography",
        "encoding sura written_characters headings order_exact first_different",
        rows,
    )
    _, words = alphabet(raw)
    needed = {"BB00007", "BB00010"}
    for p, f, l, b, h in records(raw, ("BB",)):
        if p not in needed:
            continue
        ix = [0] + b
        paras = {k: [words[w] for w in h[ix[k - 1] : ix[k]]] for k in range(1, len(ix))}
        if p == "BB00007":
            for r in read("source-gloss-proposals"):
                t = r["proposal"]
                assert t == BLANK or t in paras[int(r["paragraph"])], r
        else:
            target, starts = paras, ix
        needed.remove(p)
        if not needed:
            break
    assert not needed
    return target, starts


def load(raw, q, s, o, d):
    target, starts = write_source_audit(raw, q, s, o)
    ann = read("asr-markup")
    seen = read("asr-open-readings")
    pred = read("asr-forecast")
    assert len(ann) == len(seen) == len(pred) == 73
    names = "".join(r["letter"] for r in ann)
    forecasts = list(predict(names))
    assert forecasts[0] == (1, True, "ولاية", "ولاية")
    cards = []
    checks = []
    output = []
    with (D.parents[1] / "number-readings" / "first-named" / "names.csv").open() as f:
        older = list(csv.DictReader(f))
    assert len(older) == 73
    for j, (a, check, call, expect, prev) in enumerate(
        zip(ann, seen, forecasts, pred, older, strict=True), 1
    ):
        k, elig, ordword, mode = call
        assert (
            j
            == int(a["index"])
            == int(check["index"])
            == int(expect["Q103_simple_position"])
            == int(prev["ordinal"])
        )
        p, n, gi = int(a["paragraph"]), int(a["letter_word"]), int(a["gloss_offset"])
        ch = a["letter"]
        assert (p, n, ch, "1") == (
            int(prev["paragraph"]),
            int(prev["word"]),
            prev["letter"],
            prev["explicit"],
        )
        assert (ch, ordword, mode) == (expect["letter"], expect["kth"], expect["mode"])
        heading = target[p][n - 1]
        assert heading == "ال" + NAME[ch], (j, n, heading, ch)
        w = target[p][n : n + 12]
        assert len(w) == 12 and "الحرف" not in w
        assert (w[gi - 1] if gi else BLANK) == a["gloss"], j
        ci = int(check["offset"])
        assert (w[ci - 1] if ci else "X") == check["form"], j
        cards.append([j, p, n, heading, " ".join(w)])
        checks.append([j, ch, gi, ci, int(gi == ci)])
        output.append(
            dict(
                j=j,
                p=p,
                n=n,
                ch=ch,
                k=k,
                pos=starts[p - 1] + n,
                elig=elig,
                kth=ordword,
                mode=mode,
                w=w,
                gloss=a["gloss"],
                reader_head=check["head"],
                offset=gi,
            )
        )
    write(d, "asr-windows", "ordinal paragraph word headed tokens", cards)
    write(
        o,
        "asr-reader-check",
        "ordinal letter matching_initial_offset open_offset same_offset",
        checks,
    )
    return output


def distribution(arr):
    """Exact conditional null. Randomize indexed source calls inside letters.
    Positions exceeding the capacity of the input are excluded. True blanks within
    capacity are included and moved. Repeated forms occur with their multiplicity.
    """
    n = len(arr)
    assert n <= 11

    @lru_cache(None)
    def go(mask):
        i = mask.bit_count()
        if i == n:
            return Counter({0: 1})
        total = Counter()
        for j, r in enumerate(arr):
            if mask >> j & 1:
                continue
            inc = int(r["kth"] in arr[i]["w"])
            for sc, m in go(mask | 1 << j).items():
                total[sc + inc] += m
        return total

    z = go(0)
    assert sum(z.values()) == math.factorial(n)
    return z


def exact(rows):
    by = defaultdict(list)
    for r in rows:
        if r["elig"]:
            by[r["ch"]].append(r)
    hist = Counter({0: 1})
    for arr in by.values():
        next_hist = Counter()
        for a, m in hist.items():
            for b, n in distribution(arr).items():
                next_hist[a + b] += n * m
        hist = next_hist
    return hist


def stats(rows, o):
    hits = []
    tests = []
    counts = []
    for r in rows:
        for method in ("kth", "mode"):
            t = r[method]
            w = r["w"]
            eligible = t != BLANK
            hitidx = w.index(t) + 1 if t in w else 0
            article = int(t in w or "ال" + t in w)
            hits.append(
                [
                    r["j"],
                    r["p"],
                    r["n"],
                    r["pos"],
                    r["ch"],
                    r["k"],
                    method,
                    t,
                    int(eligible),
                    hitidx,
                    int(hitidx == 1),
                    int(t == r["gloss"] and eligible),
                    article,
                    int(t == r["reader_head"] and eligible),
                    sha256(" ".join(w).encode()).hexdigest(),
                ]
            )
    write(
        o,
        "asr-words",
        "index paragraph heading_word global_word letter occurrence rule proposed called first_offset immediate head diagnostic_article open_head window_sha256",
        hits,
    )
    rng = Random(SEED)
    for label, a, b in [("first", 1, 19), ("rest", 20, 73), ("pooled", 1, 73)]:
        for sans in (0, 1):
            g = [r for r in rows if a <= r["j"] <= b and not (sans and r["ch"] == "ن")]
            for key in ["kth", "mode", "mode_where_kth"]:
                m = "mode" if key.startswith("mode") else key
                seen = [
                    r for r in g if r[m] != BLANK and (key != "mode_where_kth" or r["kth"] != BLANK)
                ]
                n = sum(r[m] in r["w"] for r in seen)
                counts.append(
                    [
                        label,
                        sans,
                        key,
                        len(g),
                        len(seen),
                        sum(r[m] == r["w"][0] for r in seen),
                        n,
                        sum(r[m] == r["gloss"] for r in seen),
                        sum(r[m] in r["w"] or "ال" + r[m] in r["w"] for r in seen),
                        sum(r[m] == r["reader_head"] for r in seen),
                    ]
                )
                if key != "kth":
                    continue
                hist = exact(g)
                den = sum(hist.values())
                expect = sum(k * v for k, v in hist.items()) / den
                ge = sum(v for k, v in hist.items() if k >= n)
                # The exact distribution replaces the Monte Carlo test within letters.
                # Across letters use the stipulated 9999 shuffles of called forms.
                trials = 9999
                calls = [r[m] for r in seen]
                more = total = 0
                for _ in range(trials):
                    rng.shuffle(calls)
                    z = sum(t in r["w"] for r, t in zip(seen, calls, strict=True))
                    more += int(z >= n)
                    total += z
                tests.append(
                    [
                        label,
                        sans,
                        n,
                        f"{expect:.5f}",
                        ge,
                        den,
                        f"{ge / den:.7f}",
                        f"{min(1, 2 * ge / den):.7f}" if not sans and label != "pooled" else "",
                        f"{total / trials:.5f}",
                        more,
                        trials,
                        f"{(more + 1) / (trials + 1):.6f}",
                    ]
                )
    write(
        o,
        "asr-counts",
        "group omit_nun rule all_positions calls immediate within12 assigned_head with_article open_head",
        counts,
    )
    write(
        o,
        "asr-order",
        "group omit_nun within12 expected_by_letter ge permutations p_order p_two_groups weak_mean weak_ge weak_trials weak_p",
        tests,
    )
    print(*[r for r in counts if not r[1]], sep="\n")
    print(*[r for r in tests if not r[1]], sep="\n")


def runs(rows, o):
    seq = []
    for key in ("kth", "mode"):
        for ok, group in groupby(rows, key=lambda r: r[key] != BLANK):
            if not ok:
                continue
            g = list(group)
            seq.append(
                [key, g[0]["j"], g[-1]["j"], len(g), int(len(g) >= 8), " ".join(r[key] for r in g)]
            )
    write(o, "asr-runs", "rule first last words eligible unedited", seq)
    print("Reader runs", [(r[0], r[1], r[2]) for r in seq if r[4]])


def main(raw, q, s, o, d):
    o.mkdir(parents=True, exist_ok=True)
    d.mkdir(parents=True, exist_ok=True)
    rows = load(raw, q, s, o, d)
    stats(rows, o)
    runs(rows, o)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
