"""Measure the cost of allowing a deletion, on clean and disrupted passages."""

from collections import Counter, defaultdict
from pathlib import Path
from itertools import permutations
import sys
import numpy as np
from read_streams import lang, family, AR, FA
from stride_controls import selected, key, number
from stride_model import study
from distance_cases import reservations, digest
from distance_model import training, SCALE, distinct
from intact_spans import library, save
from intact_middle import PERMS
from number_lookup import write
from read_screen import load

HERE = Path(__file__).resolve().parent
L = ("ar", "fa")
S = (1, 3)
SEEN = ("intact", "insert", "matched", "exchange", "scramble")
METHOD = ("gain", "center")
CAL = 200
TOTAL = 600
DROP = np.array([list(range(j)) + list(range(j + 1, 7)) for j in range(1, 6)])
ORDER = DROP[:, PERMS]
assert ORDER.shape == (5, 24, 6)
assert np.array_equal(ORDER[:, 0], DROP)


def sample(cache):
    excluded = {family(b.k) for t in selected(cache).values() for b in t}
    for group in reservations(cache)[:2]:
        excluded.update(family(b.k) for rows in group.values() for b, _ in rows)
    excluded.update(family(k) for k in ("BH00004", "BH00007", "BH00690"))
    pool = defaultdict(list)
    used = set(excluded)
    seen = set()
    for book in study(cache):
        assert book.k not in seen
        seen.add(book.k)
        gr = family(book.k)
        if gr in used:
            continue
        code = lang(book.w)
        if code not in L:
            continue
        spans = [
            (a, b)
            for a, b in zip(book.p, book.p[1:])
            if b - a >= 80 and lang(book.w[a:b]) == code
        ]
        if not spans:
            continue
        used.add(gr)
        a, b = spans[number("leave-paragraph", book.k) % len(spans)]
        start = a + 1 + number("leave-start", book.k) % (b - a - 22)
        assert a < start and start + 21 < b
        note = dict(
            pin=book.k,
            family=gr,
            language=code,
            word=start + 1,
            local=book.at(start),
            paragraph_span=[a + 1, b],
        )
        pool[code].append((note, tuple(book.w[a:b]), start - a))
    ret = []
    for c in L:
        assert len(pool[c]) >= TOTAL
        seq = sorted(pool[c], key=lambda row: key("leave-alone", row[0]["family"], row[0]["pin"]))
        for i, (info, words, at) in enumerate(seq[:TOTAL]):
            info.update(
                case=i + 1, subset=("calibration" if i < CAL else "test"), position=2 + i % 5
            )
            ret.append((info, words, at))
    assert len({m["family"] for m, _, _ in ret}) == len(ret)
    return dict(excluded=len(excluded), pool={c: len(pool[c]) for c in L}), ret


def flags(t):
    w = t.startswith("و")
    st = t[int(w) :]
    return w, st.startswith("ال"), t in AR or t in FA


def distance(u, v):
    return (
        sum(i != j for k in (0, -1) for i, j in zip(flags(u[k]), flags(v[k]))),
        abs(sum(map(len, u)) - sum(map(len, v))),
    )


def flat(bits):
    return tuple(t for v in bits for t in v)


def session(row, size):
    note, words, start = row
    uid = note["pin"]
    j = note["position"] - 1
    a = start + (7 if size == 1 else 0)
    seven = [words[a + i * size : a + (i + 1) * size] for i in range(7)]
    assert all(len(v) == size for v in seven)
    avail = [i for i in range(len(words) - size + 1) if i + size + 5 <= start or i >= start + 26]
    i = avail[number("leave-donor", uid, size) % len(avail)]
    k = min(
        avail,
        key=lambda x: (
            distance(words[x : x + size], seven[-1]),
            key("leave-matched", uid, size, x),
        ),
    )
    r = sorted(range(7), key=lambda x: key("leave-scramble", uid, size, x))

    def add(donor, exchange=False):
        s = seven[:6]
        if exchange:
            s[1], s[4] = s[4], s[1]
        s.insert(j, words[donor : donor + size])
        return s

    cases = [seven, add(i), add(k), add(i, True), [seven[ix] for ix in r]]
    assert Counter(flat(cases[0])) == Counter(flat(cases[-1]))
    assert Counter(flat(cases[1])) == Counter(flat(cases[3]))
    base = note["paragraph_span"][0]
    info = dict(
        size=size,
        at=a + base,
        donors=[i + base, k + base],
        order=[x + 1 for x in r],
        donor_distances=[distance(words[t : t + size], seven[-1]) for t in (i, k)],
        repeated_donor=[v[j] in seven[:6] for v in cases[1:3]],
        indistinguishable=[
            sum(flat(v[:h] + v[h + 1 :]) == flat(seven[:6]) for h in range(1, 6)) > 1
            for v in cases[1:3]
        ],
        same_donor=cases[1] == cases[2],
        same_scramble=cases[-1] == seven,
        sha256=[digest(flat(u)) for u in cases],
    )
    return info, cases


def values(model, sets):
    # 7 end words crossed with 7 initial words. All 5 deletions, each with
    # the ends held fixed and all 24 interior orders. No whole-piece rewards.
    raw = []
    for group in sets:
        assert len(group) == 7
        raw.extend([v[-1] for v in group] + [v[0] for v in group])
    c = model.codes.matrix(raw)
    q = np.arange(len(sets) * 49)
    off = (q // 49) * 14
    d = model.values(c, off + q % 49 // 7, off + 7 + q % 7).reshape(-1, 7, 7).astype(np.int64)
    j = np.arange(1, 6)
    gain = d[:, j - 1, j + 1] - d[:, j - 1, j] - d[:, j, j + 1]
    before = d[:, np.arange(6), np.arange(1, 7)].sum(axis=1)
    orders = d[:, ORDER[:, :, :-1], ORDER[:, :, 1:]].sum(axis=3)
    assert orders.shape == (len(sets), 5, 24)
    # Recompute by splicing each deletion and re-summing the five links.
    assert np.array_equal(orders[:, :, 0], gain + before[:, None])
    centered = orders[:, :, 0] * 24 - orders.sum(axis=2)
    return [
        dict(gain=g.tolist(), center=m.tolist(), before=int(p))
        for g, m, p in zip(gain, centered, before)
    ]


def slow(model, pieces):
    def score(bits):
        edges = [x for a, b in zip(bits, bits[1:]) for x in (a[-1], b[0])]
        return int(model.score(edges)[::2].sum())

    before = score(pieces)
    g = []
    m = []
    for j in range(1, 6):
        u = pieces[:j] + pieces[j + 1 :]
        s = score(u)
        g.append(s - before)
        m.append(24 * s - sum(score([u[0], *v, u[-1]]) for v in permutations(u[1:5])))
    return dict(gain=g, center=m, before=before)


def score_all(model, records):
    data = []
    pending = []
    jobs = []

    def flush():
        out = values(model, pending)
        assert len(pending) == len(jobs) == len(out)
        for j, o in zip(jobs, out):
            j.update(o)
        jobs.clear()
        pending.clear()

    for row in records:
        info = dict(row[0], parts={})
        data.append(info)
        for size in S:
            meta, sets = session(row, size)
            meta["scores"] = {t: {} for t in SEEN}
            info["parts"][str(size)] = meta
            pending.extend(sets)
            jobs.extend(meta["scores"].values())
            if len(jobs) >= 400:
                flush()
    if jobs:
        flush()
    for i in (0, CAL - 1, CAL, TOTAL - 1, TOTAL + CAL, 2 * TOTAL - 1):
        for size in S:
            meta, sets = session(records[i], size)
            for j in (0, 1, 4):
                assert data[i]["parts"][str(size)]["scores"][SEEN[j]] == slow(model, sets[j])
    return data


def duplicates(records):
    # Full passages and the exact six pieces to be recovered. The AB check
    # includes only the actual training/calibration/test paragraphs.
    marks = (6, 7, 18, 21)
    d = {m: defaultdict(list) for m in marks}
    for doc in records:
        fields, words, start = doc
        for size in S:
            a = start + (7 if size == 1 else 0)
            for n in (size * 6, size * 7):
                d[n][words[a : a + n]].append(fields["pin"])
    hits = {m: defaultdict(set) for m in marks}
    first = {m: set(q[0] for q in d[m]) for m in marks}
    return d, hits, first


def audit_duplicates(paths, records):
    d, hits, first = duplicates(records)
    for bucket, _, w, _ in distinct(paths[:2]):
        for n in d:
            for j in range(len(w) - n + 1):
                if w[j] in first[n] and (s := w[j : j + n]) in d[n]:
                    hits[n][s].add(bucket)
    out = {}
    meta = {q[0]["pin"]: q[0] for q in records}
    for n in d:
        overlap = Counter()
        for phrase, ids in d[n].items():
            for k in ids:
                x = meta[k]
                group = x["language"] + "_" + x["subset"]
                if hits[n].get(phrase):
                    overlap[group + "_AB_any"] += 1
                    if any(b < 2 for b in hits[n][phrase]):
                        overlap[group + "_AB_fit"] += 1
                if len(ids) > 1:
                    overlap[group + "_repeat"] += 1
                if any(meta[t]["subset"] != x["subset"] for t in ids):
                    overlap[group + "_other_split"] += 1
        out[str(n)] = dict(
            unique=len(d[n]),
            summary=dict(overlap),
            duplicate_groups=[u for u in d[n].values() if len(u) > 1],
            ab={k: sorted(hits[n][s]) for s, v in d[n].items() if s in hits[n] for k in v},
        )
    return out


def decision(x, threshold):
    high = max(x)
    unique = x.count(high) == 1
    winner = x.index(high) + 2 if unique else 0
    return winner if high > threshold else 0, winner


def aggregate(rows, n, method, cut):
    data = {}
    paired = Counter()
    for typ in SEEN:
        total = Counter()
        for item in rows:
            entry = item["parts"][str(n)]
            aimed = typ in ("insert", "matched", "exchange")
            target = item["position"] if aimed else None
            x = entry["scores"][typ][method]
            choice, winner = decision(x, cut)
            total.update(
                n=1,
                zero=int(max(x) == 0),
                above_zero=int(max(x) > 0),
                zero_exists=int(0 in x),
                unique=int(winner > 0),
                forced_right=int(target == winner),
                forced_tie=int(winner == 0),
                above=int(max(x) > cut),
                decline=int(not choice),
                right=int(choice == target),
                wrong=int(choice > 0 and choice != target),
            )
            if target:
                total["target_in_top"] += int(x[target - 2] == max(x))
                total["target_zero"] += int(x[target - 2] == 0)
        assert total["n"] == total["decline"] + total["right"] + total["wrong"] == len(rows)
        data[typ] = dict(total)
    diagnostics = Counter()
    for item in rows:
        entry = item["parts"][str(n)]
        for r, name in enumerate(("insert", "matched")):
            for f in ("repeated_donor", "indistinguishable"):
                diagnostics[name + "_" + f] += entry[f][r]
        diagnostics["same_donor"] += entry["same_donor"]
        diagnostics["same_scramble"] += entry["same_scramble"]

        def code(typ):
            pos, _ = decision(entry["scores"][typ][method], cut)
            if not pos:
                return "decline"
            return (
                "right"
                if pos == item["position"] and typ not in ("intact", "scramble")
                else "wrong"
            )

        paired[" / ".join(map(code, SEEN))] += 1
    return dict(data=data, paired=dict(sorted(paired.items())), diagnostics=dict(diagnostics))


def results(data, dup):
    out = {}
    for c in L:
        rows = [m for m in data if m["language"] == c]
        assert len(rows) == TOTAL
        for n in S:
            overlaps = dup[str(6 * n)]
            failed = set(k for k, l in overlaps["ab"].items() if min(l) < 2)
            failed.update(k for g in overlaps["duplicate_groups"] for k in g)
            sub = [m for m in rows[CAL:] if m["pin"] not in failed]
            keyname = c + str(n)
            out[keyname] = {}
            for method in METHOD:
                maximum = sorted(
                    max(m["parts"][str(n)]["scores"]["intact"][method]) for m in rows[:CAL]
                )
                cut = maximum[190]
                out[keyname][method] = dict(
                    threshold=cut,
                    calibration_maxima=maximum,
                    calibration=aggregate(rows[:CAL], n, method, cut),
                    test=aggregate(rows[CAL:], n, method, cut),
                    test_without_overlap=aggregate(sub, n, method, cut),
                )
    return out


def selected_seven(paths, model, summary):
    panels = load(HERE / "intrusion.json")["panels"]
    picked = [(t, u) for t, p in panels.items() if t[1:] in ("BB", "BH") for u in p["winners"]]
    assert len(picked) == 7
    books = {k: w for k, w, _, _ in library(paths, {u["pin"] for _, u in picked})}
    output = []
    for t, u in picked:
        w = books[u["pin"]]
        pieces = [w[a - 1 : b] for a, b in u["spans"]]
        assert len(pieces) == 7
        x = values(model, [pieces])[0]
        assert x == slow(model, pieces)
        for j, rec in enumerate(u["scores"]):
            assert rec["omit"] == j + 2
            if not any(rec["inherited"]):
                # A mask may still suppress other links in the 24 orders.
                assert len(flat(pieces[: j + 1] + pieces[j + 2 :])) == rec["n"]
        c = lang(w)
        pos = u["omit"]
        i = x["gain"].index(max(x["gain"])) + 2 if x["gain"].count(max(x["gain"])) == 1 else 0
        out = dict(
            panel=t,
            pin=u["pin"],
            language=c,
            lengths=list(map(len, pieces)),
            scores=x,
            selected=pos,
            raw_top=i,
            selected_gain=x["gain"][pos - 2],
            decisions={
                k: decision(x["gain"], v["gain"]["threshold"])[0]
                for k, v in summary.items()
                if c not in L or k.startswith(c)
            },
        )
        output.append(out)
    return output


def run(paths, details):
    assert decision([8, 9, 11, 7, 0], 11) == (0, 4)
    assert decision([12, 14, 14, 5, 9], 9) == (0, 0)
    assert decision([-2, 0, 9, 2, 3], 8) == (4, 4)
    assert decision([1, 8, 3, 4, 11], 8) == (6, 6)
    meta, records = sample(paths[0])
    print(meta, flush=True)
    model, stats = training(paths[:2])
    prev = load(HERE / "distance-model.json")
    assert all(prev[k] == v for k, v in stats.items())
    dup = audit_duplicates(paths, records)
    data = score_all(model, records)
    summary = results(data, dup)
    cases = selected_seven(paths, model, summary)
    save(data, details)
    return dict(
        scale=SCALE,
        center_scale=24 * SCALE,
        order=list(SEEN),
        selection=meta,
        duplicates=dup,
        panels=summary,
        previous=cases,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
