#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Checks on the doublet study. Python 3.9 stdlib. study.py is imported, never changed.

python3 -B audit.py                 arithmetic on the summary.json beside this file
python3 -B audit.py summary.json    the same for a named file
python3 -B audit.py RAW OUT         rechecks P5 and P6 and the reserve; writes OUT/audit.json

RAW holds records.csv, records.tsv and forms-index.tsv, as study.py reads them.
OUT must be new or empty. Split 4 is counted here, never scored. See audit.md.
"""
import csv
import json
import math
import random
import sys
from array import array
from collections import Counter, defaultdict, namedtuple
from pathlib import Path

HERE = Path(__file__).resolve().parent
LONG = 20                     # a shared run this long marks two versions of one text
BOOT = 999
Bab = namedtuple("Bab", "tok panel")
BANDS = ("gap_1", "gap_2_12")
VARIANTS = ("as_run", "control_clean", "particles_ignored", "strict", "strict_content")


def tidy(x):
    if isinstance(x, dict):
        return {str(k): tidy(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [tidy(v) for v in x]
    return round(x, 6) if isinstance(x, float) else x


# ------------------------------------------------------- arithmetic on summary.json
def zero_bound(n):
    """Highest rate still compatible (one-sided 95%) with no hit in n independent trials."""
    return 1 - .05 ** (1.0 / n) if n else None


def permutation_floor(n_true, n_control, strata):
    """Smallest reachable p with one true unit per stratum and the kindest spread of controls."""
    if not strata or n_true != strata:
        return None
    q, r = divmod(n_control, strata)
    return 1.0 / ((1 + q) ** (strata - r) * (2 + q) ** r)


def only(d, cond):
    return {k.split(": ", 1)[1]: v for k, v in d.items() if k.startswith(cond + ": ")}


def same_root(b):
    gone, held = only(b["excluded"], "doublet"), only(b["reserve_eligible_unscored"], "doublet")
    wide, near = b["gap_2_12"]["doublet"], b["gap_1"]["doublet"]
    con = b["gap_2_12"]["doublet_minus_other"]
    sites, silent = wide.get("sites", 0), gone.get("no prediction", 0)
    new = (sum(gone.values()) - gone.get("recovery root", 0) + sum(held.values())
           + sites + near.get("sites", 0))
    cells = [b[g][c] for g in BANDS for c in ("doublet", "other", "reversed")]
    out = {"separated_doublets_outside_known_roots": new, "rule_abstains": silent,
           "abstention_rate": silent / new if new else None,
           "P1_sites": sites, "P1_roots": wide["roots"], "P1_pair_types": wide["pair_types"],
           "P1_hits": wide.get("inside", 0),
           "P1_sites_if_reserve_were_added": sites + held.get("gap_2_12", 0),
           "P1_smallest_possible_p": .5 ** wide["roots"],
           "P2_smallest_possible_p": permutation_floor(con["n_true"], con["n_control"], con["strata"]),
           "all_new_sites_any_condition_or_gap": sum(c.get("sites", 0) for c in cells),
           "all_hits_any_condition_or_gap": sum(c.get("inside", 0) for c in cells)}
    if not wide.get("inside", 0):
        out["upper_95_rate_if_sites_independent"] = zero_bound(sites)
        out["upper_95_rate_if_roots_are_units"] = zero_bound(wide["roots"])
    return out


def continuation(c, draws=20):
    n, m = c["sites"], c["mean_ordered_overlap"]
    return {"sites": n, "roots": c["roots"], "smallest_possible_p": .5 ** c["roots"],
            "shared_words_total_forward": n * m["forward"],
            "shared_words_total_reversed": n * m["reversed"],
            "control_words_over_all_draws": n * m["other_forward"] * draws,
            "works_reported": c["works"], "works_exceed_sites": c["works"] > n,
            "order_test_had_no_informative_root": c["p_order"] == 1.0
                                                  and c["root_mean_order_gain"] == 0.0}


def link(r):
    a, b = r["adjacent_in_the_Bab"], r["not_adjacent"]
    p, q = a["pair_mean_exact"], b["pair_mean_exact"]
    se = math.sqrt(p * (1 - p) / r["n_true"] + q * (1 - q) / r["n_control"])
    d = r["difference"]
    return {"site_hit_rate_adjacent": a["exact_hits"] / a["sites"],
            "site_hit_rate_control": b["exact_hits"] / b["sites"],
            "unstratified_difference": p - q, "stratified_difference": d, "p": r["p"],
            "rough_se": se, "rough_95_interval": [d - 1.96 * se, d + 1.96 * se]}


def arithmetic(path):
    s = json.loads(path.read_text(encoding="utf-8"))
    tok, res = s["input"], s["results"]
    rec = res["main_all_languages"]["recovery"]
    one, wide = rec["gap_1"], rec["gap_2_12"]
    early = [x for x in one if x[2] <= 3]
    gone = res["main_all_languages"]["BH"]["excluded"]
    known = sum(v for k, v in gone.items() if k.endswith(": recovery root"))
    return {
        "arabic_label_share_of_tokens": {
            p: tok["tokens_%s_ar" % p] / sum(v for k, v in tok.items()
                                             if k.startswith("tokens_%s_" % p))
            for p in ("BB", "BH")},
        "same_root_block_identical_to_main": {
            n: res[n]["BH"] == res["main_arabic"]["BH"]
            for n in ("index_spelling", "loose_spelling")},
        "same_root": {n: same_root(r["BH"]) for n, r in res.items()},
        "continuation": {n: continuation(r["continuation"]) for n, r in res.items()},
        "links": {n + ":" + k: link(r[k]) for n, r in res.items()
                  for k in ("link_1", "link_2") if k in r},
        "known_roots": {
            "one_word_gap_sites": len(one), "one_word_gap_hits": sum(x[4] for x in one),
            "sites_at_paragraph_word_1_to_3": len(early), "hits_there": sum(x[4] for x in early),
            "wider_gap_sites": sum(wide.values()),
            "wider_gap_hits": sum(v for k, v in wide.items() if k.endswith(":hit")),
            "total_agrees_with_exclusion_tally": len(one) + sum(wide.values()) == known}}


# ------------------------------------------------------------ checks that need RAW
def whole_bab(study, cfg, docs, words):
    """Every record of the Bab whatever its language label, in the spelling of cfg."""
    at, memo, out = {k: n for n, k in enumerate(cfg.kstr)}, {}, []
    for d in docs:
        if d.panel != "BB":
            continue
        if d.pin not in cfg.tok:
            for x in set(d.ids):
                if x not in memo:
                    if words[x] is None:
                        raise SystemExit("unknown word id in " + d.pin)
                    memo[x] = at[study.fold(words[x], cfg.mode)]
            cfg.tok[d.pin] = array("i", [memo[x] for x in d.ids])
        out.append(d)
    return out


def spaced(cfg, records, gap):
    """Definite pairs with this many words between, attached particles ignored as in study.scan."""
    kb, kc, out = cfg.kbase, cfg.kclit, set()
    for d in records:
        t, s = cfg.tok[d.pin], 0
        for e in d.ends:
            for i in range(s, e - gap - 1):
                a, b = t[i], t[i + gap + 1]
                if kb[a] >= 0 and kb[b] >= 0 and kc[b] in ("", "و"):
                    out.add((kb[a], kb[b]))
            s = e
    return out


def bigrams(cfg):
    size, big = len(cfg.kstr), Counter()
    for d in cfg.panel["BB"]:
        t, s = cfg.tok[d.pin], 0
        for e in d.ends:
            v = t[s:e].tolist()
            big.update([x * size + y for x, y in zip(v, v[1:])])
            s = e
    return big


def best_links(cfg, g, pairs, big):
    """Recompute the study's best link and its matching stratum, which bridge() does not return."""
    size, name = len(cfg.kstr), cfg.kstr
    left, right = {q // size for q in pairs}, {q % size for q in pairs}
    after, before, memo, out = defaultdict(dict), defaultdict(dict), {}, {}
    for q, n in big.items():
        x, y = divmod(q, size)
        if x in left:
            after[x][y] = n
        if y in right:
            before[y][x] = n

    def top(side, table, k):
        if (side, k) not in memo:
            v = table.get(k, {})
            memo[(side, k)] = sorted(v, key=lambda m: (-v[m], name[m]))[:40]
        return memo[(side, k)]

    for q in pairs:
        x, y = divmod(q, size)
        sx, py, rows = after.get(x, {}), before.get(y, {}), []
        if g == 1:
            for m in sx.keys() & py.keys():
                if m not in (x, y):
                    rows.append((sx[m] * py[m] / cfg.kcnt[m], (m,), min(sx[m], py[m])))
        else:
            for m in top(0, after, x):
                for n in top(1, before, y):
                    c = big.get(m * size + n)
                    if c and len({x, y, m, n}) == 4:
                        rows.append((sx[m] * c * py[n] / (cfg.kcnt[m] * cfg.kcnt[n]), (m, n),
                                     min(sx[m], c, py[n])))
        best = min(rows, key=lambda r: (-r[0], [name[m] for m in r[1]]))
        out[q] = best[1], (min(4, int(math.log2(best[2]))), min(6, int(math.log2(len(rows)))))
    return out


def weighted_difference(rows, weight):
    """The study's stratified difference, with each target work given a weight."""
    cell, arms = defaultdict(lambda: [0, 0]), defaultdict(lambda: ([], []))
    for q, st, lab, work, hit in rows:
        w = weight[work]
        if w:
            c = cell[(st, lab, q)]
            c[0] += w * hit
            c[1] += w
    for (st, lab, _), (h, n) in cell.items():
        arms[st][lab].append(h / n)
    top = total = 0.0
    for ctl, own in arms.values():
        if ctl and own:
            w = len(ctl) * len(own) / (len(ctl) + len(own))
            top += w * (sum(own) / len(own) - sum(ctl) / len(ctl))
            total += w
    return top / total if total else None


def compare(study, rows, rng, interval):
    val = defaultdict(list)
    for q, st, lab, _, hit in rows:
        val[(st, lab, q)].append(hit)
    units = [(st, lab, study.mean(v)) for (st, lab, _), v in sorted(val.items())]
    res = study.strat_perm(units, 4999, rng)
    for lab, name in ((1, "adjacent"), (0, "control")):
        mine = [r for r in rows if r[2] == lab]
        works = Counter(r[3] for r in mine if r[4])
        hits = sum(works.values())
        res[name] = {"pair_types": len({r[0] for r in mine}), "sites": len(mine), "hits": hits,
                     "works_with_hits": len(works),
                     "largest_work_share_of_hits": max(works.values()) / hits if hits else None}
    if interval:
        works = sorted({r[3] for r in rows})
        got = []
        for _ in range(BOOT if works else 0):
            d = weighted_difference(rows, Counter(rng.choices(works, k=len(works))))
            if d is not None:
                got.append(d)
        got.sort()
        if got:
            res["interval_95_resampling_works"] = [got[int(.025 * len(got))],
                                                   got[min(len(got) - 1, int(.975 * len(got)))]]
    return res


def recheck(study, cfg, g, whole, big, rng):
    """The study's own P5/P6 pairs and sites, relabelled and filtered."""
    _, live = study.bridge(cfg, g, rng)
    size, kb, run = len(cfg.kstr), cfg.kbase, study.RUN
    links = best_links(cfg, g, {z["q"] for z in live}, big)
    beside = spaced(cfg, cfg.panel["BB"], 0)
    beside_all, recall = spaced(cfg, whole, 0), spaced(cfg, whole, g)
    copies = study.copied(Bab(cfg.tok, {"BB": whole}), [
        (z["pin"], max(z["s"], z["i"] - run + 1), min(z["j"], z["e"] - run)) for z in live])
    rows, count, types = {v: [] for v in VARIANTS}, Counter(), defaultdict(set)
    for n, z in enumerate(live):
        q, t, lab = z["q"], cfg.tok[z["pin"]], z["lab"]
        want, stratum = links[q]
        base = (kb[q // size], kb[q % size])
        hit = int(tuple(t[z["i"] + 1:z["j"]]) == z["want"])
        arm = "adjacent" if lab else "control"
        count["best link differs from study.py"] += want != z["want"]
        if hit and all(m in cfg.stop for m in z["want"]):
            count[arm + ": hits made only of the Bab's 150 commonest words"] += 1

        def add(variant, label):
            rows[variant].append((q, stratum, label, z["d"].family or z["pin"], hit))

        mislabelled = not lab and base in beside
        if mislabelled:
            types["control pair types adjacent in the Bab apart from a particle"].add(q)
        add("as_run", lab)
        add("particles_ignored", 1 if lab or mislabelled else 0)
        if not mislabelled:
            add("control_clean", lab)
        short, copy = z["e"] - z["s"] < run, n in copies
        count[arm + ": sites in paragraphs too short for the copy test"] += short
        count[arm + ": sites copied from Bab texts without the Arabic label"] += copy
        if base in recall:
            types[arm + " pair types with wording of this length in the Bab, any particle or label"].add(q)
        if short or copy or base in recall or (not lab and base in beside_all):
            continue
        add("strict", lab)
        if any(m not in cfg.stop for m in z["want"]):
            add("strict_content", lab)
    out = {v: compare(study, rows[v], rng, v in ("as_run", "strict")) for v in VARIANTS}
    out["counts"] = dict(count)
    out["counts"].update({k: len(v) for k, v in types.items()})
    return out


def reserve_counts(study, docs, words, cfg):
    """Counts only. No reserved passage is compared with a prediction."""
    held, splits, blank = study.RESERVE, defaultdict(set), 0
    for d in docs:
        if d.panel in ("BH", "AB"):
            if d.family:
                splits[(d.panel, d.family)].add(d.split)
            else:
                blank += 1
    out = {"families_in_reserve": sum(held in v for v in splits.values()),
           "families_in_reserve_and_another_split": sum(held in v and len(v) > 1
                                                        for v in splits.values()),
           "records_without_family": blank}
    grams, long_enough, found = defaultdict(set), 0, set()
    for d in cfg.panel["BH"]:
        if d.split == held:
            v = cfg.tok[d.pin].tolist()
            long_enough += len(v) >= LONG
            for i in range(len(v) - LONG + 1):
                grams[hash(tuple(v[i:i + LONG]))].add(d.pin)
    for d in cfg.panel["BH"]:
        if d.split != held:
            v = cfg.tok[d.pin].tolist()
            for i in range(len(v) - LONG + 1):
                h = hash(tuple(v[i:i + LONG]))
                if h in grams:
                    found |= grams[h]
    out["arabic_BH_reserve_records_of_%d_words_or_more" % LONG] = long_enough
    out["of_those_sharing_such_a_run_with_unreserved_BH"] = len(found)
    cards = HERE / "coordinates.csv"
    if cards.exists():
        split = {d.pin: d.split for d in docs}
        with open(cards, encoding="utf-8", newline="") as f:
            out["cards_from_reserve"] = sum(split.get(r["pin"]) == held for r in csv.DictReader(f))
    every = study.Cfg(docs, words, "main", None)
    sites, _ = study.prepare(every, "BH", study.source(every)[0])
    known = Counter()
    for x in sites:
        if x["prior"] and x["gap"] and x["pred"] is not None:
            known["%s: %s" % (BANDS[x["gap"] > 1],
                              "reserve" if x["d"].split == held else "other splits")] += 1
    out["known_root_sites_scored_by_recovery"] = dict(known)
    return out


def from_raw(raw, out):
    if out.exists() and any(out.iterdir()):
        raise SystemExit("OUT must be new or empty")
    sys.path.insert(0, str(HERE))
    import study

    def say(x):
        print(x, file=sys.stderr, flush=True)

    docs, words, _ = study.load(raw)
    cfg = study.Cfg(docs, words, "main", {"ar"})
    whole = whole_bab(study, cfg, docs, words)
    say("loaded")
    big, rng = bigrams(cfg), random.Random("doublet-audit-1")
    report = {"links": {}}
    path = HERE / "summary.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    for g in (1, 2):
        r = recheck(study, cfg, g, whole, big, rng)
        if old:
            was = old["results"]["main_arabic"]["link_%d" % g]
            r["reproduces_summary"] = {k: [was[k], r["as_run"][k], was[k] == r["as_run"][k]]
                                       for k in ("difference", "n_true", "n_control")}
        report["links"]["P%d" % (4 + g)] = r
        say("P%d done" % (4 + g))
    report["reserve"] = reserve_counts(study, docs, words, cfg)
    out.mkdir(parents=True, exist_ok=True)
    text = json.dumps(tidy(report), ensure_ascii=False, indent=1)
    (out / "audit.json").write_text(text + "\n", encoding="utf-8")
    print(text)


def main():
    a = sys.argv[1:]
    if len(a) == 2:
        from_raw(Path(a[0]), Path(a[1]))
    elif len(a) < 2:
        found = arithmetic(Path(a[0]) if a else HERE / "summary.json")
        print(json.dumps(tidy(found), ensure_ascii=False, indent=1))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
