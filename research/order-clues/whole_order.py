"""A second gate on the five remaining joins, including an unscored family sample."""

from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
import sys
from read_streams import Book, family, lang
from stage import read
from circle_text import conjunctions
from stride_controls import selected, key, number
from distance_cases import reservations, digest
from distance_model import training
from intact_spans import load as unpack, save
from read_screen import load
from leave_alone import (
    L,
    S,
    SEEN,
    values,
    session,
    slow,
    flat,
    sample,
    decision,
    audit_duplicates,
)
from number_lookup import write

HERE = Path(__file__).resolve().parent
NEW = SEEN + ("neighbor",)


def held(cache):
    old = unpack("leave-details.json.gz")
    omit = {z["family"] for z in old}
    omit.update(family(b.k) for a in selected(cache).values() for b in a)
    for group in reservations(cache)[:2]:
        omit.update(family(b.k) for a in group.values() for b, _ in a)
    omit.update(family(k) for k in ("BH00004", "BH00007", "BH00690"))
    omit.update(family(z["pin"]) for z in load(HERE / "leave-alone.json")["previous"])
    seen = {family(k) for k, _, _ in read(cache) if k.startswith("BH")}
    used = set(omit)
    seqs = defaultdict(list)
    for k, group in groupby(read(cache), key=lambda t: t[0]):
        gr = family(k)
        if gr in used or (k.startswith("BB") and gr in seen):
            continue
        b = Book(k, ((j, tuple(conjunctions(s).split())) for _, j, s in group))
        c = {"BB": "ar", "BH": "fa"}[k[:2]]
        if lang(b.w) != c:
            continue
        p = [(a, z) for a, z in zip(b.p, b.p[1:]) if z - a >= 60 and lang(b.w[a:z]) == c]
        if not p:
            continue
        used.add(gr)
        a, z = p[number("whole-paragraph", k) % len(p)]
        at = a + 1 + number("whole-start", k) % (z - a - 22)
        assert a < at and at + 21 < z
        info = dict(
            pin=k, family=gr, language=c, word=at + 1, local=b.at(at), paragraph_span=[a + 1, z]
        )
        seqs[c].append((info, tuple(b.w[a:z]), at - a))
    out = []
    for c in L:
        order = sorted(seqs[c], key=lambda r: key("whole-order", r[0]["family"], r[0]["pin"]))
        for i, (meta, w, at) in enumerate(order[:300]):
            meta.update(case=i + 1, subset="transfer", position=2 + i % 5, swap=2 + i % 4)
            out.append((meta, w, at))
    assert len({r["family"] for r, _, _ in out}) == len(out)
    assert not any(r["family"] in omit for r, _, _ in out)
    return dict(excluded=len(omit), available={c: len(v) for c, v in seqs.items()}), out


def new_cases(row, n):
    note, group = session(row, n)
    s = row[0]["swap"] - 1
    alt = group[0].copy()
    alt[s], alt[s + 1] = alt[s + 1], alt[s]
    group.append(alt)
    note["same_neighbor"] = group[0] == alt
    note["sha256"].append(digest(flat(alt)))
    assert Counter(flat(alt)) == Counter(flat(group[0]))
    return note, group


def test(model, source):
    out = []
    for i in range(0, len(source), 25):
        jobs = []
        which = []
        for row in source[i : i + 25]:
            record = dict(row[0], parts={})
            out.append(record)
            for n in S:
                m, pieces = new_cases(row, n)
                record["parts"][str(n)] = m
                m["scores"] = {c: {} for c in NEW}
                which.extend(m["scores"].values())
                jobs.extend(pieces)
        for j, z in zip(which, values(model, jobs)):
            j.update(z)
        if i % 100 == 0:
            assert which[-1] == slow(model, jobs[-1])
    return out


def after(x):
    return x["before"] + max(x["gain"])


def study(rows, n, g, r, transfer=False):
    keys = NEW if transfer else SEEN
    result = {}
    patterns = Counter()
    for k in keys:
        c = Counter()
        for a in rows:
            s = a["parts"][str(n)]["scores"][k]
            pos, _ = decision(s["gain"], g)
            target = a["position"] if k in ("insert", "matched", "exchange") else None
            survive = after(s) > r
            c["n"] += 1
            c["high_sum"] += survive
            c["ties"] += s["gain"].count(max(s["gain"])) > 1
            for mode, choice in (("gain", pos), ("joint", pos if survive else 0)):
                status = "decline" if not choice else "correct" if target == choice else "mistake"
                c[mode + "_" + status] += 1
                if choice and k == "neighbor":
                    c[mode + "_either_moved"] += choice in (a["swap"], a["swap"] + 1)
        for mode in ("gain", "joint"):
            for status in ("decline", "correct", "mistake"):
                c[mode + "_" + status] += 0
            assert sum(c[mode + "_" + u] for u in ("decline", "correct", "mistake")) == len(rows)
        result[k] = dict(c)
    for a in rows:
        detail = a["parts"][str(n)]
        seq = []
        for k in keys:
            s = detail["scores"][k]
            pos, _ = decision(s["gain"], g)
            seq.append(str(pos if after(s) > r else 0))
        patterns["".join(seq)] += 1
    return dict(
        cases=result,
        paired=dict(sorted(patterns.items())),
        identity_neighbor=sum(a["parts"][str(n)].get("same_neighbor", False) for a in rows),
        identity_exchange=sum(
            a["parts"][str(n)]["sha256"][1] == a["parts"][str(n)]["sha256"][3] for a in rows
        ),
    )


def run(paths, detail):
    old = unpack("leave-details.json.gz")
    prev = load(HERE / "leave-alone.json")
    bounds = {}
    for c in L:
        for n in S:
            k = c + str(n)
            t = prev["panels"][k]["gain"]
            calibration = [
                row["parts"][str(n)]["scores"]
                for row in old
                if row["language"] == c and row["subset"] == "calibration"
            ]
            x = sorted(max(d["intact"]["gain"]) for d in calibration)
            assert t["calibration_maxima"] == x and t["threshold"] == x[190]
            y = sorted(after(d["scramble"]) for d in calibration)
            assert len(x) == len(y) == 200
            bounds[k] = dict(gain=x[190], sum=y[190], scrambled=y)
    pop, transfer = held(paths[0])
    print(pop, flush=True)
    _, prev_rows = sample(paths[0])
    assert all(
        x[0]["pin"] == u["pin"] and x[0]["word"] == u["word"] for x, u in zip(prev_rows, old)
    )
    duplicates = audit_duplicates(paths, prev_rows + transfer)
    model, m = training(paths[:2])
    known = load(HERE / "distance-model.json")
    assert all(known[k] == v for k, v in m.items())
    data = test(model, transfer)
    save(data, detail)
    panels = {}
    for c in L:
        for n in S:
            k = c + str(n)
            g, r = bounds[k]["gain"], bounds[k]["sum"]
            a = [d for d in old if d["language"] == c and d["subset"] == "test"]
            b = [d for d in data if d["language"] == c]
            prior = study(a, n, g, r)
            for u, h in prior["cases"].items():
                original = prev["panels"][k]["gain"]["test"]["data"][u]
                assert [h["gain_" + el] for el in ("correct", "mistake", "decline")] == [
                    original[el] for el in ("right", "wrong", "decline")
                ]
            dp = duplicates[str(n * 6)]
            rm = {z for group in dp["duplicate_groups"] for z in group}
            rm.update([z for z, l in dp["ab"].items() if min(l) < 2])
            t = study(b, n, g, r, True)
            subset = study([d for d in b if d["pin"] not in rm], n, g, r, True)
            panels[k] = dict(old_test=prior, transfer=t, transfer_no_repeats=subset)
    heads = []
    for d in prev["previous"]:
        x = d["scores"]
        links = after(x)
        req = {}
        for k, p in d["decisions"].items():
            pos, _ = decision(x["gain"], bounds[k]["gain"])
            assert pos == p
            req[k] = pos if links > bounds[k]["sum"] else 0
        heads.append(
            dict(
                pin=d["pin"], selected=d["selected"], best=links, original=x["before"], joint=req
            )
        )
    return dict(
        bounds=bounds,
        controls=list(NEW),
        selection=pop,
        duplicates=duplicates,
        panels=panels,
        previous=heads,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
