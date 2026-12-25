#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""python3 -B study.py RAW OUT      Python 3.9 stdlib. Design and definitions: plan.md

Does a doublet of the Bab (two adjacent definite words of one root) specify the
exact word Baha'u'llah has between the same two words, and does the wording that
follows it continue? Every prediction is made from the Bab's text only.
"""
import csv
import hashlib
import itertools
import json
import math
import os
import random
import sys
import unicodedata
from array import array
from collections import Counter, defaultdict
from pathlib import Path

SEED = "doublet-expansion-1"
MAXGAP = 12
BANDS = (("gap_2_12", 2, MAXGAP), ("gap_1", 1, 1))
RESERVE = "4"
RUN = 7                       # a shared run of this many words marks a copy
CONT, CONT_MIN = 15, 8        # words compared after a pair
STOP_N = 150
SRC_CAP, SITE_CAP, PAIR_CAP, DRAWS = 10, 600, 12, 20
BRIDGE_CAP = {1: 1500, 0: 3000}
MIN_SITES, MIN_ROOTS = 20, 8
PRIOR = {"علي": "ly", "بهي": "bhy", "طهر": "thr"}
TRIAD = "PAE"                 # positive, active participle, elative
CONDS = ("doublet", "other", "reversed")

# ------------------------------------------------------------------ spelling
CODE = {ord("ی"): "ي", ord("ى"): "ي", ord("ې"): "ي", ord("ک"): "ك", ord("ڪ"): "ك"}
MAIN = dict(CODE)
MAIN.update({ord("ہ"): "ه", ord("ھ"): "ه", ord("ە"): "ه", ord("ة"): "ه",
             ord("ٱ"): "ا", ord("ء"): "", ord("ـ"): ""})
PREFIX = (("وبال", "وب"), ("ولل", "ول"), ("وال", "و"), ("فال", "ف"), ("بال", "ب"),
          ("كال", "ك"), ("لل", "ل"), ("ال", ""))
EXCLUDE = {"الذين", "اللذين", "اللتين", "اللذان", "اللتان", "اللهم", "الهنا", "الهكم", "الهيه"}


def fold(w, mode):
    if mode == "index":
        return w.translate(CODE)
    w = unicodedata.normalize("NFKD", w)
    w = "".join(c for c in w if unicodedata.category(c) not in ("Mn", "Me", "Cf")).translate(MAIN)
    if mode == "loose" and w.endswith("ا"):
        at = w.find("ال")
        if 0 <= at <= 1 and len(w) - at == 6 and w[at + 2] == "ا":
            w = w[:-1] + "ي"
    return w


def written(w):
    """Letters as written: vowel marks off, hamza seats and final ta kept."""
    w = unicodedata.normalize("NFC", w)
    return "".join(c for c in w if unicodedata.category(c) not in ("Mn", "Me", "Cf")
                   and c != "ـ").translate(CODE)


def parse(k):
    """Definite word -> (attached particle, article + stem); otherwise (None, None)."""
    for pre, c in PREFIX:
        if k.startswith(pre):
            stem = k[len(pre):]
            if len(stem) < 3 or "ال" + fold(stem, "main") in EXCLUDE:
                return None, None
            return c, "ال" + stem
    return None, None


def analyses(stem):
    """Letter-pattern readings: root -> (class, feminine)."""
    out = {}

    def add(x, y, z, cls, fem):
        r = x + y + z
        if "ا" not in r and r not in out:
            out[r] = (cls, fem)

    s0 = fold(stem, "main")
    todo = [(s0, 0)]
    if len(s0) >= 4 and s0.endswith("ه"):
        todo.append((s0[:-1], 1))
    for s, f in todo:
        n = len(s)
        if n == 3:
            add(s[0], s[1], s[2], "P", f)
            if s[1] == "ا":
                add(s[0], s[2], s[2], "A", f)
            if s[0] == "ا":
                add(s[1], s[2], s[2], "E", f)
        elif n == 4:
            if s[0] == "ا":
                add(s[1], s[2], s[3], "E", f)
            if s[1] == "ا":
                add(s[0], s[2], s[3], "A", f)
            if s[2] in "يو":
                add(s[0], s[1], s[3], "P", f)
            if s[3] in "اي" and not f:
                add(s[0], s[1], s[2], "E", 1)
            if s[0] == "م":
                add(s[1], s[2], s[3], "M", f)
            if s[2] == "ا":
                add(s[0], s[1], s[3], "N", f)
        elif n == 5:
            if s[0] == "م" and s[3] == "و":
                add(s[1], s[2], s[4], "M", f)
            if s[0] == "م" and s[2] in "ات":
                add(s[1], s[3], s[4], "M", f)
            if s[:2] == "مت":
                add(s[2], s[3], s[4], "M", f)
            if (s[0], s[3]) in (("ا", "ا"), ("ت", "ي")):
                add(s[1], s[2], s[4], "N", f)
        elif n == 6:
            if s[:3] == "مست":
                add(s[3], s[4], s[5], "M", f)
            if s[:2] == "مت" and s[3] == "ا":
                add(s[2], s[4], s[5], "M", f)
    return out


# ------------------------------------------------------------------- loading
class Doc(object):
    __slots__ = ("pin", "family", "panel", "lang", "split", "ends", "ids")


def load(raw):
    meta = {}
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            meta[r["pin"].strip()] = (r["family"].strip(), r["panel"].strip(),
                                      r["lang"].strip(), r["split"].strip())
    found = {}
    with open(raw / "forms-index.tsv", encoding="utf-8") as f:
        for line in f:
            q = line.rstrip("\r\n").split("\t")
            if len(q) >= 3:
                found[int(q[0])] = q[2]
    words = [None] * (max(found) + 1)
    for n, w in found.items():
        words[n] = w
    docs, info = [], Counter()
    with open(raw / "records.tsv", encoding="utf-8") as f:
        for line in f:
            q = line.split()
            if not q:
                continue
            n = int(q[4])
            ends = [int(x) for x in q[5:5 + n]]
            total = ends[-1] if ends else 0
            at = 5 + n
            if len(q) - at == total + 1 and int(q[at]) == total:
                at += 1
            if len(q) - at != total or len(ends) != n or ends != sorted(ends):
                raise SystemExit("records.tsv: cannot parse " + q[0])
            if q[0] not in meta:
                raise SystemExit("records.tsv: pin missing from records.csv " + q[0])
            d = Doc()
            d.pin = q[0]
            d.family, d.panel, d.lang, d.split = meta[q[0]]
            if (d.lang, d.split) != (q[2], q[3]):
                info["metadata_disagreements"] += 1
            info["records"] += 1
            info["tokens"] += total
            info["tokens_" + d.panel + "_" + d.lang] += total
            if d.panel in ("BB", "BH", "AB"):
                d.ends = ends
                d.ids = array("i", [int(x) for x in q[at:]])
                docs.append(d)
    docs.sort(key=lambda x: x.pin)
    return docs, words, dict(info)


class Cfg(object):
    """One spelling rule and one choice of languages."""

    def __init__(self, docs, words, mode, langs):
        self.mode, self.loose = mode, mode == "loose"
        self.kstr, self.changed = [], 0
        seen, kid = {}, array("i", [-1]) * len(words)
        for t, w in enumerate(words):
            if w is None:
                continue
            k = fold(w, mode)
            if k not in seen:
                seen[k] = len(self.kstr)
                self.kstr.append(k)
            kid[t] = seen[k]
            self.changed += k != w
        self.kbase, self.kclit, self.bstr, self.ban, bid = array("i"), [], [], [], {}
        for k in self.kstr:
            c, b = parse(k)
            self.kclit.append(c)
            if b is None:
                self.kbase.append(-1)
                continue
            if b not in bid:
                bid[b] = len(self.bstr)
                self.bstr.append(b)
                self.ban.append(analyses(b[2:]))
            self.kbase.append(bid[b])
        self.panel, self.tok = {"BB": [], "BH": [], "AB": []}, {}
        for d in docs:
            if langs is None or d.lang in langs:
                self.panel[d.panel].append(d)
                self.tok[d.pin] = array("i", [kid[x] for x in d.ids])
                if len(d.ids) and min(self.tok[d.pin]) < 0:
                    raise SystemExit("unknown word id in " + d.pin)
        self.kcnt = Counter()
        for d in self.panel["BB"]:
            self.kcnt.update(self.tok[d.pin])
        self.bcnt = [0] * len(self.bstr)
        for k, n in self.kcnt.items():
            if self.kbase[k] >= 0:
                self.bcnt[self.kbase[k]] += n
        self.roots = defaultdict(list)
        for b, an in enumerate(self.ban):
            if self.bcnt[b]:
                for r, (cls, fem) in an.items():
                    self.roots[r].append((b, cls, fem))
        top = sorted(self.kcnt, key=lambda k: (-self.kcnt[k], self.kstr[k]))
        self.stop = set(top[:STOP_N])
        self._pair, self._pred = {}, {}

    def pair(self, a, b):
        """(root, class a, class b, gender) for two degrees of one root, else None."""
        key = (a, b)
        if key not in self._pair:
            got = None
            if a != b:
                x, y = self.ban[a], self.ban[b]
                for r in sorted(x.keys() & y.keys()):
                    (ca, ga), (cb, gb) = x[r], y[r]
                    if ca != cb and ca in TRIAD and cb in TRIAD and ga == gb:
                        got = (r, ca, cb, ga)
                        break
            self._pair[key] = got
        return self._pair[key]

    def predict(self, a, b):
        """Prediction from the Bab's vocabulary only."""
        if (a, b) not in self._pred:
            r, ca, cb, g = self.pair(a, b)
            miss = next(c for c in TRIAD if c not in (ca, cb))

            def rank(rows):
                rows = sorted(rows, key=lambda x: (-self.bcnt[x], self.bstr[x]))
                return rows[0] if rows else None

            mine = [x for x in self.roots[r] if x[0] not in (a, b)]
            self._pred[(a, b)] = {
                "root": r, "order": ca + cb, "miss": miss, "g": g,
                "cands": [x[0] for x in mine if x[2] == g],
                "pred": rank([x[0] for x in mine if x[2] == g and x[1] == miss]),
                "freq": rank([x[0] for x in mine if x[2] == g]),
                "opp": rank([x[0] for x in mine if x[2] != g and x[1] == miss])}
        return self._pred[(a, b)]

    def conj(self, k):
        return self.kclit[k] == "و" and not self.loose

    def forms(self, toks):
        """Definite words in a window, as (word, has waw)."""
        return {(self.kbase[k], self.conj(k)) for k in toks if self.kclit[k] in ("", "و")}


# -------------------------------------------------------------------- helpers
def hsh(*x):
    return int(hashlib.sha256("|".join(map(str, (SEED,) + x)).encode("utf-8")).hexdigest()[:16], 16)


def mean(v):
    v = list(v)
    return sum(v) / len(v) if v else None


def rnd(x):
    return None if x is None else round(x, 6)


def signflip(vals, rng):
    """One-sided test that the mean over independent units exceeds zero."""
    v = [x for x in vals if abs(x) > 1e-12]
    if not v:
        return 1.0
    obs = sum(v) - 1e-9
    if len(v) <= 15:
        ge = sum(sum(a * b for a, b in zip(sg, v)) >= obs
                 for sg in itertools.product((1, -1), repeat=len(v)))
        return ge / 2.0 ** len(v)
    ge = 1
    for _ in range(9999):
        ge += sum(x if rng.random() < .5 else -x for x in v) >= obs
    return ge / 10000.0


def strat_perm(units, draws, rng):
    """units: (stratum, label 1/0, value). Weighted difference and one-sided p."""
    by = defaultdict(lambda: ([], []))
    for st, lab, v in units:
        by[st][lab].append(v)
    use = [(x[1], x[0]) for _, x in sorted(by.items()) if x[0] and x[1]]
    if not use:
        return {"difference": None, "p": 1.0, "n_true": 0, "n_control": 0, "strata": 0}
    wt = [len(a) * len(b) / (len(a) + len(b)) for a, b in use]
    total = sum(wt)

    def diff(sa, na, sb, nb):
        return sa / na - sb / nb

    obs = sum(w * diff(sum(a), len(a), sum(b), len(b)) for w, (a, b) in zip(wt, use)) / total
    pools = [(a + b, len(a), len(b), sum(a) + sum(b)) for a, b in use]
    ge = 1
    for _ in range(draws):
        stat = 0.0
        for w, (pool, na, nb, tot) in zip(wt, pools):
            if na <= nb:
                sa = sum(rng.sample(pool, na))
            else:
                sa = tot - sum(rng.sample(pool, nb))
            stat += w * diff(sa, na, tot - sa, nb)
        ge += stat / total >= obs - 1e-12
    return {"difference": rnd(obs), "p": ge / (draws + 1.0), "strata": len(use),
            "n_true": sum(len(a) for a, _ in use), "n_control": sum(len(b) for _, b in use)}


def holm(ps):
    out, high, m = {}, 0.0, len(ps)
    for n, (name, p) in enumerate(sorted(ps.items(), key=lambda x: (x[1], x[0]))):
        high = max(high, min(1.0, p * (m - n)))
        out[name] = rnd(high)
    return out


def copied(cfg, spans):
    """Indices of spans (pin, first start, last start) with a RUN-gram in the Bab."""
    need = defaultdict(list)
    for n, (pin, x, y) in enumerate(spans):
        t = cfg.tok[pin]
        for q in range(x, y + 1):
            need[tuple(t[q:q + RUN])].append(n)
    hit = set()
    for d in cfg.panel["BB"]:
        t, s = cfg.tok[d.pin], 0
        for e in d.ends:
            if e - s >= RUN:
                par = t[s:e].tolist()
                for g in zip(*(par[z:] for z in range(RUN))):
                    if g in need:
                        hit.update(need[g])
            s = e
    return hit


# ------------------------------------------------------- same-root pair sites
def scan(cfg, panel, hi):
    """Closest ordered a ... b with 0..hi words between, inside a paragraph."""
    kb, kc, out = cfg.kbase, cfg.kclit, []
    for d in cfg.panel[panel]:
        t, s = cfg.tok[d.pin], 0
        for p, e in enumerate(d.ends, 1):
            recent = []
            for j in range(s, e):
                b = kb[t[j]]
                if b < 0:
                    continue
                if kc[t[j]] in ("", "و"):
                    nearer = set()
                    for i, a in reversed(recent):
                        gap = j - i - 1
                        if gap > hi or a == b:
                            break
                        if a not in nearer and cfg.pair(a, b):
                            out.append({"d": d, "pin": d.pin, "p": p, "s": s, "e": e,
                                        "i": i, "j": j, "a": a, "b": b, "gap": gap})
                        nearer.add(a)
                recent.append((j, b))
                if len(recent) > hi + 2:
                    recent.pop(0)
            s = e
    return out


def source(cfg):
    adj, mids = defaultdict(list), defaultdict(set)
    for x in scan(cfg, "BB", 1):
        if x["gap"] == 0:
            x["root"] = cfg.pair(x["a"], x["b"])[0]
            adj[(x["a"], x["b"])].append(x)
        else:
            mids[(x["a"], x["b"])].add(cfg.kbase[cfg.tok[x["pin"]][x["i"] + 1]])
    return dict(adj), dict(mids)


def prepare(cfg, panel, adj):
    sites, tally = [], Counter()
    for x in scan(cfg, panel, MAXGAP):
        a, b = x["a"], x["b"]
        x["cond"] = "doublet" if (a, b) in adj else "reversed" if (b, a) in adj else "other"
        tally["found:" + x["cond"]] += 1
        if not (cfg.bcnt[a] and cfg.bcnt[b]):
            tally["dropped, word absent from the Bab"] += 1
            continue
        x.update(cfg.predict(a, b))
        x["prior"] = x["root"] in PRIOR
        sites.append(x)
    spans = []
    for x in sites:
        s, e, i, j = x["s"], x["e"], x["i"], x["j"]
        spans.append((x["pin"], max(s, i - RUN + 1), min(j, e - RUN)))
    for x in sites:
        s, e, i, j = x["s"], x["e"], x["i"], x["j"]
        spans.append((x["pin"], max(s, i - CONT), min(j - RUN + 1, e - RUN)))
    hit = copied(cfg, spans)
    for n, x in enumerate(sites):
        x["copy"], x["copy_before"] = n in hit, n + len(sites) in hit
    return sites, tally


def evaluate(cfg, sites, pool, rng):
    """Score one condition and band. Also returns units for the P2 contrast."""
    c, roots, works = Counter(), defaultdict(list), Counter()
    units, hits_root, hits_work, rows, uni, frq = defaultdict(list), Counter(), Counter(), [], 0.0, 0.0
    windows = []
    for x in sites:
        t, i, j, k = cfg.tok[x["pin"]], x["i"], x["j"], x["gap"]
        w = cfg.conj(t[j])
        want, inside = (x["pred"], w), cfg.forms(t[i + 1:j])
        flank = []
        if i - k >= x["s"]:
            flank.append(cfg.forms(t[i - k:i]))
        if j + k < x["e"]:
            flank.append(cfg.forms(t[j + 1:j + k + 1]))
        hit, sides = int(want in inside), [int(want in f) for f in flank]
        c["sites"] += 1
        c["inside"] += hit
        works[x["d"].family] += 1
        if hit:
            hits_root[x["root"]] += 1
            hits_work[x["d"].family] += 1
        windows.append(((x["a"], x["b"]), x["root"], x["miss"], x["g"], w, inside))
        if flank:
            c["sites_with_flank"] += 1
            c["inside_where_flank"] += hit
            c["flank_windows"] += len(flank)
            c["flank_hits"] += sum(sides)
            delta = hit - mean(sides)
            roots[x["root"]].append(delta)
            units[(x["root"], x["order"] + str(x["g"]))].append(delta)
        else:
            c["sites_without_flank"] += 1
        # which word: agreement and choice
        c["frequency_rule_inside"] += (x["freq"], w) in inside
        c["wrong_conjunction"] += not cfg.loose and (x["pred"], not w) in inside
        c["wrong_gender"] += x["opp"] is not None and (x["opp"], w) in inside
        stem = cfg.bstr[x["pred"]][2:]
        c["article_missing"] += any(cfg.kstr[q] in (stem, "و" + stem) for q in t[i + 1:j])
        there = {b for b in x["cands"] if (b, w) in inside}
        if there:
            c["agreeing_same_root_word_present"] += 1
            c["of_those_predicted"] += x["pred"] in there
            uni += len(there) / len(x["cands"])
            frq += sum(cfg.bcnt[b] for b in there) / sum(cfg.bcnt[b] for b in x["cands"])
        rows.append({"pin": x["pin"], "p": x["p"], "word": i - x["s"] + 1, "gap": k, "root": x["root"],
                     "pred": cfg.bstr[x["pred"]], "inside": hit, "flanks": sides})
    # predictions exchanged between roots
    pairs = sorted({(q[0], q[1], q[2], q[3]) for q in windows})
    swaps = []
    if pairs:
        for _ in range(999):
            use = {}
            for ab, r, m, g in pairs:
                opts = pool[(m, g)]
                for _t in range(6):
                    o = opts[rng.randrange(len(opts))]
                    if o[0] != r:
                        use[ab] = o[1]
                        break
            swaps.append(sum((use.get(q[0]), q[4]) in q[5] for q in windows))
    out = {k: int(v) for k, v in c.items()}
    n = c["sites"]
    out.update({
        "roots": len({q[1] for q in windows}), "pair_types": len({q[0] for q in windows}),
        "works": len(works), "inside_rate": rnd(c["inside"] / n) if n else None,
        "flank_rate": rnd(c["flank_hits"] / c["flank_windows"]) if c["flank_windows"] else None,
        "root_mean_inside_minus_flank": rnd(mean(mean(v) for v in roots.values())),
        "p_inside_over_flank": signflip([mean(v) for v in roots.values()], rng),
        "roots_with_hits": len(hits_root), "works_with_hits": len(hits_work),
        "largest_root_share_of_hits": rnd(max(hits_root.values()) / c["inside"]) if hits_root else None,
        "largest_work_share_of_hits": rnd(max(hits_work.values()) / c["inside"]) if hits_work else None,
        "choice_expected_uniform": rnd(uni), "choice_expected_by_frequency": rnd(frq),
        "swapped_root_mean_hits": rnd(mean(swaps)),
        "p_swapped_root": (1 + sum(z >= c["inside"] for z in swaps)) / 1000.0 if swaps else 1.0,
        "sufficient": c["sites_with_flank"] >= MIN_SITES and len(roots) >= MIN_ROOTS})
    return out, units, rows


def t1(cfg, sites, mids, rng):
    tally, live, held, seen = Counter(), [], [], set()
    for x in sites:
        if x["gap"] == 0:
            continue
        why = ("recovery root" if x["prior"] else "no prediction" if x["pred"] is None else
               "recall, the Bab has the triple" if x["pred"] in mids.get((x["a"], x["b"]), ()) else
               "copy" if x["copy"] else None)
        if why:
            tally[x["cond"] + ": " + why] += 1
            continue
        t = cfg.tok[x["pin"]]
        sig = (x["a"], x["b"]) + tuple(t[max(x["s"], x["i"] - 3):min(x["e"], x["j"] + 4)])
        if x["d"].split == RESERVE:
            held.append((sig, x))
        elif sig in seen:
            tally[x["cond"] + ": repeated surroundings"] += 1
        else:
            seen.add(sig)
            live.append(x)
    reserve = Counter()
    for sig, x in held:
        if sig not in seen:
            seen.add(sig)
            reserve[x["cond"] + (": gap_1" if x["gap"] == 1 else ": gap_2_12")] += 1
    pool = defaultdict(set)
    for x in live:
        pool[(x["miss"], x["g"])].add((x["root"], x["pred"]))
    pool = {k: sorted(v) for k, v in pool.items()}
    res, rows = {"excluded": dict(tally), "reserve_eligible_unscored": dict(reserve)}, {}
    for band, lo, hi in BANDS:
        res[band], units = {}, {}
        for cond in CONDS:
            pick = [x for x in live if x["cond"] == cond and lo <= x["gap"] <= hi]
            res[band][cond], units[cond], rows[band + ":" + cond] = evaluate(cfg, pick, pool, rng)
        both = [(k[1], lab, mean(v)) for lab, cond in ((1, "doublet"), (0, "other"))
                for k, v in sorted(units[cond].items())]
        con = strat_perm(both, 4999, rng)
        con["sufficient"] = all(res[band][q]["sufficient"] for q in ("doublet", "other"))
        res[band]["doublet_minus_other"] = con
    return res, rows, live


# ---------------------------------------------------------- longer continuation
def lcs(a, b):
    if not a or not b or not set(a) & set(b):
        return 0
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for n, y in enumerate(b):
            cur.append(prev[n] + 1 if x == y else max(prev[n + 1], cur[n]))
        prev = cur
    return prev[-1]


def grams(v):
    return {tuple(v[q:q + RUN]) for q in range(len(v) - RUN + 1)}


def sustained(cfg, sites, adj, rng):
    tally, targets, seen = Counter(), [], set()
    for x in sites:
        if x["cond"] != "doublet" or x["prior"]:
            continue
        post = cfg.tok[x["pin"]][x["j"] + 1:min(x["e"], x["j"] + 1 + CONT)].tolist()
        if len(post) < CONT_MIN:
            tally["fewer than 8 words follow"] += 1
        elif x["copy_before"]:
            tally["copy"] += 1
        elif x["d"].split == RESERVE:
            tally["reserve, unscored"] += 1
        elif (x["a"], x["b"]) + tuple(post[:CONT_MIN]) in seen:
            tally["repeated"] += 1
        else:
            seen.add((x["a"], x["b"]) + tuple(post[:CONT_MIN]))
            targets.append((x, post))
    targets.sort(key=lambda q: hsh("target", q[0]["pin"], q[0]["i"], q[0]["j"]))
    per, keep = Counter(), []
    for x, post in targets:
        if per[(x["a"], x["b"])] < PAIR_CAP and len(keep) < SITE_CAP:
            per[(x["a"], x["b"])] += 1
            keep.append((x, post))
    by_pair, by_pin, pool = {}, defaultdict(list), []
    for ab in sorted(adj):
        if adj[ab][0]["root"] in PRIOR:
            continue
        rows, seen = [], set()
        for o in adj[ab]:
            post = cfg.tok[o["pin"]][o["j"] + 1:min(o["e"], o["j"] + 1 + CONT)].tolist()
            if len(post) >= CONT_MIN and tuple(post[:CONT_MIN]) not in seen:
                seen.add(tuple(post[:CONT_MIN]))
                rows.append((o, post, grams(post)))
        rows.sort(key=lambda q: hsh("source", q[0]["pin"], q[0]["i"]))
        by_pair[ab] = rows[:SRC_CAP]
        for r in rows:
            pool.append(r)
            by_pin[r[0]["pin"]].append(r)

    def other(src, root):
        for opts, tries in ((by_pin[src[0]["pin"]], 8), (pool, 40)):
            for _ in range(tries):
                o = opts[rng.randrange(len(opts))]
                if o[0]["root"] != root:
                    return o
        return None

    def score(srcs, x, post):
        def content(v):
            return [k for k in v if k not in cfg.stop and cfg.kbase[k] not in (x["a"], x["b"])]
        tgt, g, best, back, who = content(post), grams(post), 0, 0, None
        for o in srcs:
            if o is None or g & o[2]:
                continue
            c = content(o[1])
            n = lcs(c, tgt)
            back = max(back, lcs(c, tgt[::-1]))
            if n > best:
                best, who = n, o
        return best, back, who

    more, order, tops, ctops = defaultdict(list), defaultdict(list), [], []
    obs3, ctl3, n_sites = 0, 0.0, 0
    sums = Counter()
    for x, post in keep:
        srcs = by_pair.get((x["a"], x["b"]))
        if not srcs:
            tally["the Bab's doublet has no usable continuation"] += 1
            continue
        n_sites += 1
        f, b, who = score(srcs, x, post)
        cf, cb = [], []
        for n in range(DRAWS):
            u, v, cw = score([other(o, x["root"]) for o in srcs], x, post)
            cf.append(u)
            cb.append(v)
            if n == 0 and cw:
                ctops.append((u, x, cw[0]))
        if who:
            tops.append((f, x, who[0]))
        obs3 += f >= 3
        ctl3 += mean(u >= 3 for u in cf)
        sums["forward"] += f
        sums["reversed"] += b
        sums["other_forward"] += mean(cf)
        sums["other_reversed"] += mean(cb)
        more[x["root"]].append(f - mean(cf))
        order[x["root"]].append((f - b) - (mean(cf) - mean(cb)))
    enough = n_sites >= MIN_SITES and len(more) >= MIN_ROOTS
    res = {"excluded": dict(tally), "sites": n_sites, "roots": len(more),
           "works": len({x["d"].family for x, _ in keep}),
           "mean_ordered_overlap": {k: rnd(v / n_sites) for k, v in sums.items()} if n_sites else {},
           "sites_with_three_or_more": obs3, "expected_from_other_doublets": rnd(ctl3),
           "root_mean_gain_over_other": rnd(mean(mean(v) for v in more.values())),
           "root_mean_order_gain": rnd(mean(mean(v) for v in order.values())),
           "p_continuation": signflip([mean(v) for v in more.values()], rng),
           "p_order": signflip([mean(v) for v in order.values()], rng), "sufficient": enough}
    return res, tops, ctops


def chain(cfg, sites, adj):
    """Do two successive doublets keep the order they have in the Bab?"""
    def follow(rows):
        by = defaultdict(list)
        for x in rows:
            by[(x["pin"], x["p"])].append(x)
        for _, v in sorted(by.items()):
            v.sort(key=lambda q: (q["i"], q["j"]))
            for x, y in zip(v, v[1:]):
                if 0 < y["i"] - x["j"] <= 40 and x["root"] != y["root"]:
                    yield x, y, (x["a"], x["b"]), (y["a"], y["b"])

    src, tgt, seen, known = Counter(), Counter(), set(), 0
    for _, _, u, v in follow([o for q in adj.values() for o in q]):
        src[(u, v)] += 1
    rows = [x for x in sites if x["cond"] == "doublet" and not x["copy"] and x["d"].split != RESERVE]
    for x, y, u, v in follow(rows):
        sig = tuple(cfg.tok[x["pin"]][x["i"]:y["j"] + 1])
        if sig in seen:
            continue
        seen.add(sig)
        if x["prior"] and y["prior"]:
            known += 1
        else:
            tgt[(u, v)] += 1
    keep = turn = ties = 0
    for u, v in sorted({tuple(sorted(q)) for q in tgt}):
        s = src[(u, v)] - src[(v, u)]
        t = tgt[(u, v)] - tgt[(v, u)]
        if not s:
            continue
        if not t:
            ties += 1
        elif (s > 0) == (t > 0):
            keep += 1
        else:
            turn += 1
    n = keep + turn
    p = sum(math.comb(n, k) for k in range(keep, n + 1)) / 2.0 ** n if n else 1.0
    return {"source_ordered_pairs": len(src), "target_pairs_seen": len(tgt), "same_order": keep,
            "opposite_order": turn, "tied": ties, "p": rnd(p), "sufficient": n >= 10,
            "known_root_pairs_set_aside": known}


# ------------------------------------------------------ links between any roots
def bridge(cfg, g, rng):
    kb, kc, size = cfg.kbase, cfg.kclit, len(cfg.kstr)

    def places():
        for d in cfg.panel["BH"]:
            if d.split == RESERVE:
                continue
            t, s = cfg.tok[d.pin], 0
            for p, e in enumerate(d.ends, 1):
                for x in range(s, e - g - 1):
                    a, b = t[x], t[x + g + 1]
                    if kb[a] >= 0 and kb[b] >= 0 and kc[b] in ("", "و") and kb[a] != kb[b]:
                        yield d, p, s, e, x, a * size + b
                s = e

    pairs = {q[5] for q in places()}
    pairs = {q for q in pairs if not cfg.ban[kb[q // size]].keys() & cfg.ban[kb[q % size]].keys()}
    big, spaced = Counter(), set()
    for d in cfg.panel["BB"]:
        t, s = cfg.tok[d.pin], 0
        for e in d.ends:
            v = t[s:e].tolist()
            big.update([x * size + y for x, y in zip(v, v[1:])])
            for x, y in zip(v, v[g + 1:]):
                if x * size + y in pairs:
                    spaced.add(x * size + y)
            s = e
    left, right = {q // size for q in pairs}, {q % size for q in pairs}
    succ, pred = defaultdict(dict), defaultdict(dict)
    for q, n in big.items():
        x, y = q // size, q % size
        if x in left:
            succ[x][y] = n
        if y in right:
            pred[y][x] = n
    trim = {}

    def top(side, k, table):
        if (side, k) not in trim:
            v = table.get(k, {})
            trim[(side, k)] = sorted(v, key=lambda m: (-v[m], cfg.kstr[m]))[:40]
        return trim[(side, k)]

    def path(x, y):
        rows, sx, py = [], succ.get(x, {}), pred.get(y, {})
        if g == 1:
            small, large = (sx, py) if len(sx) <= len(py) else (py, sx)
            for m in small:
                if m in large and m != x and m != y:
                    rows.append((sx[m] * py[m] / cfg.kcnt[m], (m,), min(sx[m], py[m])))
        else:
            for m in top(0, x, succ):
                for n in top(1, y, pred):
                    c = big.get(m * size + n)
                    if c and len({x, y, m, n}) == 4:
                        rows.append((sx[m] * c * py[n] / (cfg.kcnt[m] * cfg.kcnt[n]), (m, n),
                                     min(sx[m], c, py[n])))
        if not rows:
            return None
        best = min(rows, key=lambda r: (-r[0], [cfg.kstr[m] for m in r[1]]))
        return best[1], (min(4, int(math.log2(best[2]))), min(6, int(math.log2(len(rows)))))

    chosen, room, tally = {}, dict(BRIDGE_CAP), Counter()
    for q in sorted(pairs, key=lambda q: hsh("link", g, cfg.kstr[q // size], cfg.kstr[q % size])):
        lab = 1 if q in big else 0
        if not room[lab]:
            if not any(room.values()):
                break
            continue
        if q in spaced:
            tally["recall, set aside"] += 1
            continue
        got = path(q // size, q % size)
        if got is None:
            tally["no link in the Bab"] += 1
            continue
        chosen[q] = (lab,) + got
        room[lab] -= 1
    sites, seen, per = [], set(), Counter()
    for d, p, s, e, x, q in places():
        if q in chosen and per[q] < 20:
            sig = tuple(cfg.tok[d.pin][max(s, x - 2):min(e, x + g + 4)])
            if sig not in seen:
                seen.add(sig)
                per[q] += 1
                sites.append({"d": d, "pin": d.pin, "p": p, "s": s, "e": e, "i": x,
                              "j": x + g + 1, "gap": g, "q": q})
    bad = copied(cfg, [(z["pin"], max(z["s"], z["i"] - RUN + 1), min(z["j"], z["e"] - RUN))
                       for z in sites])
    tally["copy"] = len(bad)
    val, side, swap, live = defaultdict(list), {0: [], 1: []}, Counter(), []
    for n, z in enumerate(sites):
        if n in bad:
            continue
        lab, want, _ = chosen[z["q"]]
        t, i, j = cfg.tok[z["pin"]], z["i"], z["j"]
        hit = tuple(t[i + 1:j]) == want
        val[z["q"]].append(int(hit))
        if g == 2:
            swap[lab] += tuple(t[i + 1:j]) == want[::-1]
        if i - g >= z["s"]:
            side[lab].append(int(tuple(t[i - g:i]) == want))
        if j + g < z["e"]:
            side[lab].append(int(tuple(t[j + 1:j + g + 1]) == want))
        z["lab"], z["want"], z["root"] = lab, want, z["q"]
        live.append(z)
    units = [(chosen[q][2], chosen[q][0], mean(v)) for q, v in sorted(val.items())]
    res = strat_perm(units, 1999, rng)
    res["sufficient"] = min(res["n_true"], res["n_control"]) >= MIN_SITES
    res["tally"] = dict(tally)
    for lab, name in ((1, "adjacent_in_the_Bab"), (0, "not_adjacent")):
        qs = [q for q in val if chosen[q][0] == lab]
        res[name] = {"pair_types": len(qs), "sites": sum(len(val[q]) for q in qs),
                     "exact_hits": sum(sum(val[q]) for q in qs),
                     "pair_types_with_a_hit": sum(any(val[q]) for q in qs),
                     "pair_mean_exact": rnd(mean(mean(val[q]) for q in qs)),
                     "flank_rate": rnd(mean(side[lab])), "right_words_wrong_order": int(swap[lab])}
    return res, live


# -------------------------------------------------------------- recovery tests
def recovery(cfg, sites):
    """Earlier examples, all languages and splits, copies included. Not in any new total."""
    kb = cfg.kbase
    out = {"BB00052_paragraph_11_has_both_doublets": False, "gap_1": [], "gap_2_12": Counter()}
    for d in cfg.panel["BB"]:
        if d.pin == "BB00052" and len(d.ends) >= 11:
            v = cfg.tok[d.pin][d.ends[9]:d.ends[10]]
            got = [cfg.bstr[kb[k]] if kb[k] >= 0 else "" for k in v[:11]]
            out["BB00052_paragraph_11_has_both_doublets"] = (
                got[6:8] == ["العلي", "الاعلي"] and got[9:11] == ["البهي", "الابهي"])
    full = Counter()
    for x in sites:
        if not x["prior"] or not x["gap"] or x["pred"] is None:
            continue
        t = cfg.tok[x["pin"]]
        hit = (x["pred"], cfg.conj(t[x["j"]])) in cfg.forms(t[x["i"] + 1:x["j"]])
        name = PRIOR[x["root"]] + ":" + x["order"]
        if x["gap"] == 1:
            out["gap_1"].append([x["pin"], x["p"], x["i"] - x["s"] + 1, name, int(hit)])
            full[name] += hit
        else:
            out["gap_2_12"][name + (":hit" if hit else ":miss")] += 1
    out["gap_2_12"] = dict(out["gap_2_12"])
    out["triples_123_found"] = {"ly": full["ly:PE"], "bhy": full["bhy:PE"]}
    out["triples_123_expected"] = {"ly": 5, "bhy": 2}
    out["passed"] = (out["BB00052_paragraph_11_has_both_doublets"]
                     and all(out["triples_123_found"][q] >= n
                             for q, n in out["triples_123_expected"].items()))
    return out


# ----------------------------------------------------------- original wording
def read_forms(path, wanted):
    pins, got = {q[0] for q in wanted}, {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            cut = line.find("\t")
            if cut < 0 or line[:cut] not in pins:
                continue
            q = line.rstrip("\r\n").split("\t")
            key = (q[0], int(q[1]))
            if key in wanted:
                v = [w for w in q[2:] if w]
                if v:
                    got[key] = v
    return got


def hit_places(cfg, live):
    """Hits at doublet sites, with places where the Bab writes the same word."""
    hits = []
    for x in live:
        if x["cond"] != "doublet":
            continue
        t, i, j, k = cfg.tok[x["pin"]], x["i"], x["j"], x["gap"]
        want = (x["pred"], cfg.conj(t[j]))
        for q in range(i + 1, j):
            if cfg.kclit[t[q]] in ("", "و") and (cfg.kbase[t[q]], cfg.conj(t[q])) == want:
                hits.append(((x["pin"], x["p"]), q - x["s"], x["e"] - x["s"], t[q], k))
                break
    need, src = {h[3] for h in hits}, defaultdict(list)
    for d in cfg.panel["BB"] if need else ():
        t, s = cfg.tok[d.pin], 0
        for p, e in enumerate(d.ends, 1):
            for q in range(s, e):
                if t[q] in need and len(src[t[q]]) < 30:
                    src[t[q]].append(((d.pin, p), q - s, e - s))
            s = e
    return hits, src


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -B study.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    if out.exists() and any(out.iterdir()):
        raise SystemExit("OUT must be new or empty")
    out.mkdir(parents=True, exist_ok=True)

    def say(x):
        print(x, file=sys.stderr, flush=True)

    docs, words, info = load(raw)
    say("loaded")
    configs = (("main_arabic", "main", {"ar"}), ("index_spelling", "index", {"ar"}),
               ("loose_spelling", "loose", {"ar"}), ("main_all_languages", "main", None))
    results, details, cand, forms, spelling = {}, {}, [], {}, {}
    align = Counter()
    for name, mode, langs in configs:
        cfg = Cfg(docs, words, mode, langs)
        rng = random.Random(SEED + name)
        adj, mids = source(cfg)
        r = {"spellings_changed_from_index": cfg.changed,
             "source": {"doublet_types": len(adj), "occurrences": sum(map(len, adj.values())),
                        "roots": len({v[0]["root"] for v in adj.values()})}}
        sites, tally = prepare(cfg, "BH", adj)
        r["BH"], rows, live = t1(cfg, sites, mids, rng)
        r["BH"]["pairs"] = dict(tally)
        details[name] = rows
        say(name + ": same-root pairs done")
        r["continuation"], tops, ctops = sustained(cfg, sites, adj, rng)
        r["doublet_order"] = chain(cfg, sites, adj)
        say(name + ": continuations done")
        links = {}
        if name in ("main_arabic", "loose_spelling"):
            for g in (1, 2):
                r["link_%d" % g], links[g] = bridge(cfg, g, rng)
            say(name + ": links done")
        ab_sites, tally = prepare(cfg, "AB", adj)
        r["AB"], details[name + ":AB"], _ = t1(cfg, ab_sites, mids, rng)
        r["AB"]["pairs"] = dict(tally)
        if name == "main_all_languages":
            r["recovery"] = recovery(cfg, sites)
        results[name] = r
        if name != "main_arabic":
            continue

        # cards: hash order without regard to outcome, except the two 'top' groups
        def order(rows, tag):
            rows, used = sorted(rows, key=lambda z: hsh(tag, z["pin"], z["i"], z["j"])), set()
            for z in rows:
                if z["root"] not in used:
                    used.add(z["root"])
                    yield z, None, None

        def best(rows, tag):
            used, src = set(), set()
            for n, z, o in sorted(rows, key=lambda q: (-q[0], hsh(tag, q[1]["pin"], q[1]["i"]))):
                if z["root"] not in used and (o["pin"], o["i"]) not in src:
                    used.add(z["root"])
                    src.add((o["pin"], o["i"]))
                    yield z, o, n

        far = [x for x in live if x["gap"] >= 2]
        plan = [("fill", "doublet", 10, order([x for x in far if x["cond"] == "doublet"], "c1")),
                ("fill", "same root, no doublet", 8, order([x for x in far if x["cond"] == "other"], "c2")),
                ("fill", "reversed", 4, order([x for x in far if x["cond"] == "reversed"], "c3")),
                ("fill", "link, adjacent in the Bab", 4, order([x for x in links[2] if x["lab"]], "c4")),
                ("fill", "link, not adjacent", 4, order([x for x in links[2] if not x["lab"]], "c5")),
                ("continue", "highest continuation, own doublet", 5, best(tops, "c6")),
                ("continue", "highest continuation, other doublet", 5, best(ctops, "c7"))]
        plan = [(a, b, n, list(itertools.islice(c, n * 6))) for a, b, n, c in plan]
        hits, src = hit_places(cfg, live)
        wanted = {h[0] for h in hits} | {o[0] for v in src.values() for o in v}
        for _, _, _, rows in plan:
            for z, o, _ in rows:
                wanted.add((z["pin"], z["p"]))
                if o:
                    wanted.add((o["pin"], o["p"]))
        forms = read_forms(raw / "forms.tsv", wanted)

        def text(z):
            v = forms.get((z["pin"], z["p"]))
            if v is None or len(v) != z["e"] - z["s"]:
                align["paragraph rejected"] += 1
                return None
            t = cfg.tok[z["pin"]]
            for q in (z["i"], z["j"]):
                align["endpoint agrees" if fold(v[q - z["s"]], "main") == cfg.kstr[t[q]]
                      else "endpoint differs"] += 1
            return v

        def word_at(key, at, size):
            v = forms.get(key)
            return written(v[at]) if v and len(v) == size else None

        tally = Counter()
        for key, at, size, k, gap in hits:
            band = "gap_1" if gap == 1 else "gap_2_12"
            mine = word_at(key, at, size)
            his = {word_at(*o) for o in src[k]} - {None}
            tally[band + (": unavailable" if mine is None or not his else
                          ": same letters as the Bab" if mine in his else ": different letters")] += 1
        spelling = dict(tally)

        used_pins = set()
        for task, cond, quota, rows in plan:
            n = 0
            for z, o, sc in rows:
                if n == quota:
                    break
                if z["pin"] in used_pins:
                    continue
                v, ov = text(z), text(o) if o else None
                if v is None or (o and ov is None):
                    continue
                i, j = z["i"] - z["s"], z["j"] - z["s"]
                lo, after = max(0, i - 25), min(len(v), j + 1 + CONT)
                before = " ".join(v[lo:i])
                if task == "fill":
                    front = {"passage": "%s %s ⟦%d⟧ %s" % (before, v[i], z["gap"], v[j])}
                    back = {"missing_words": v[i + 1:j], "continuation": v[j + 1:after]}
                    blank = (i + 2, j)
                    pred = [cfg.kstr[m] for m in z["want"]] if "want" in z else [
                        ("و" if cfg.conj(cfg.tok[z["pin"]][z["j"]]) else "") + cfg.bstr[z["pred"]]]
                else:
                    oj = o["j"] - o["s"]
                    front = {"source": " ".join(ov[oj + 1:oj + 1 + CONT]),
                             "passage": "%s ⟦%d⟧" % (before, j - i + 1)}
                    back = {"missing_words": v[i:j + 1], "continuation": v[j + 1:after]}
                    blank, pred = (i + 1, j + 1), None
                cand.append({"task": task, "front": front, "back": back,
                             "where": [z["pin"], z["p"], lo + 1, j + 1, blank[0], blank[1], after],
                             "key": {"condition": cond, "prediction": pred, "gap": z["gap"],
                                     "ordered_overlap": sc, "source": (
                                         [o["pin"], o["p"], o["i"] - o["s"] + 1] if o else
                                         [[q["pin"], q["p"], q["i"] - q["s"] + 1]
                                          for q in adj.get((z.get("a"), z.get("b")), [])[:5]])}})
                used_pins.add(z["pin"])
                n += 1
            results[name].setdefault("cards", {})[cond] = {"wanted": quota, "made": n}

    # ------------------------------------------------------------- conclusions
    m = results["main_arabic"]
    gate = {"P1": (m["BH"]["gap_2_12"]["doublet"]["p_inside_over_flank"],
                   m["BH"]["gap_2_12"]["doublet"]["sufficient"]),
            "P2": (m["BH"]["gap_2_12"]["doublet_minus_other"]["p"],
                   m["BH"]["gap_2_12"]["doublet_minus_other"]["sufficient"]),
            "P3": (m["continuation"]["p_continuation"], m["continuation"]["sufficient"]),
            "P4": (m["continuation"]["p_order"], m["continuation"]["sufficient"]),
            "P5": (m["link_1"]["p"], m["link_1"]["sufficient"]),
            "P6": (m["link_2"]["p"], m["link_2"]["sufficient"])}
    adjusted = holm({k: (p if ok else 1.0) for k, (p, ok) in gate.items()})
    primary = {k: {"p": rnd(p), "holm": adjusted[k],
                   "status": "insufficient" if not ok else "passes" if adjusted[k] < .05 else "fails"}
               for k, (p, ok) in gate.items()}

    def both(a, b):
        got = {primary[a]["status"], primary[b]["status"]}
        return "supported" if got == {"passes"} else "not supported" if "fails" in got else "insufficient"

    random.Random(SEED + "cards").shuffle(cand)
    cards = ["# Cards", "",
             "⟦n⟧ stands for n withheld words. **Fill**: give the exact words, or the best one. "
             "**Continue**: which words of the first text, in what order, do you expect in the "
             "next fifteen words of the second?", ""]
    withheld, key = {}, {}
    with open(out / "coordinates.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("card,pin,paragraph,shown_from,shown_to,blank_from,blank_to,withheld_to".split(","))
        for n, c in enumerate(cand, 1):
            w.writerow([n] + c["where"])
            cards.append("## %d. %s" % (n, c["task"].capitalize()))
            cards.append("")
            if "source" in c["front"]:
                cards += ["First text: " + c["front"]["source"], ""]
            cards += [("Second text: " if "source" in c["front"] else "") + c["front"]["passage"], ""]
            withheld[n], key[n] = c["back"], c["key"]
    (out / "cards.md").write_text("\n".join(cards), encoding="utf-8")

    def dump(name, x):
        (out / name).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    dump("withheld.json", withheld)
    dump("private-key.json", {"cards": key, "sites": details})
    os.chmod(str(out / "private-key.json"), 0o600)
    dump("summary.json", {
        "seed": SEED, "input": info, "primary": primary,
        "exact_word_from_the_doublet": both("P1", "P2"), "sustained_wording": both("P3", "P4"),
        "earlier_examples_recovered": results["main_all_languages"]["recovery"]["passed"],
        "written_letters_at_hits": spelling, "results": results,
        "cards": len(cand), "enough_cards": len(cand) >= 24, "original_text_alignment": dict(align),
        "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}})
    say("wrote %d cards" % len(cand))


if __name__ == "__main__":
    main()
