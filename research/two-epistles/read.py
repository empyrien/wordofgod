#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
read.py  --  Seam-splice continuity test for the "gather two into one" instruction.

Frozen companion to read.md. Standard library only (Python 3.9+). No network,
no subprocess, no imports from other study code. Deterministic.

    python3 -B read.py RAW OUT          # run the study, write OUT
    python3 -B read.py RAW OUT --read   # print written forms of the blind packet
                                        # (needs an existing OUT; saves nothing)

RAW must contain (formats per the supervisor's description):
  forms.tsv        no header: pin TAB 1-based-paragraph TAB word TAB word ...
  forms-index.tsv  no header: integer_id TAB abjad_value TAB normalized_word
  records.csv      header: pin,family,panel,lang,split,words,paragraphs,unknown
  records.tsv      no header: pin family lang split n end1..endN totalTokens id1..idT
  catalog.csv      utf-8-sig metadata (hashed for provenance; not used in scoring)

This script SCREENS for continuity; it never claims a reading, a discovery, or
authority. Human readers judge intelligibility on the blind packet.
"""

import sys, os, json, csv, math, random, hashlib
from array import array
from collections import defaultdict

# ----------------------------------------------------------------------------
# Frozen parameters (chosen before any run; see read.md "The frozen rule").
# ----------------------------------------------------------------------------
EXPOSED_PINS   = {"BH00085", "BH00018", "BH00383"}  # held out of every decision
CENSUS_PANELS  = {"BB", "BH"}        # main census (AB reserved for confirmation)
DEV_SPLITS     = {0, 1, 2}           # tuning / calibration
HOLDOUT_SPLITS = {3, 4}              # the null the decision reads
U_MAX          = 1500                # "content word": global unigram count <= U_MAX
C_MAX          = 16                  # "informative seam": global bigram count <= C_MAX
CO_WINDOW      = 15                  # census: 3 cue classes within this token span
LEN_MIN        = 150                 # eligible record length (tokens) for pairs
LEN_MAX        = 6000
LEN_RATIO      = 2.0                 # matched pair length ratio bound
N_DONORS       = 80                  # planted split-and-rejoin donors
N_PAIRS        = 300                 # matched ordinary pairs per split-pool
EDGE_GUARD     = 20                  # keep planted cuts away from record ends
PAIR_BUDGET    = 2_000_000           # max seam-candidate evaluations per pair
MIN_ANALOG     = 5                   # census premise floor (non-exposed families)
PACKET_WIN     = 12                  # words each side of a seam in the reading packet
PACKET_MAX     = 40
SEED           = 20261225            # frozen RNG seed

STEM_WRITING = ["صحيف", "صحائف", "لوح", "الواح", "كتاب", "كتب",
                "رسال", "نامه", "مكتوب", "ورق"]
STEM_COMBINE = ["جمع", "يكجلد", "جلد", "ضم", "وصل", "الحاق",
                "ملحق", "مجموع", "جامع", "پيوست"]
TOK_NUMBER   = {"دو", "يكي", "واحد", "اثنان", "اثنتان", "هردو",
                "دوگانه", "كلتا", "يكجا", "باهم", "مع"}
STEM_IMPER   = ["بايد", "لازم", "ينبغي", "يجب", "باید"]


def die(msg, code=2):
    sys.stderr.write(msg + "\n")
    sys.exit(code)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------------------
# Loaders
# ----------------------------------------------------------------------------
def load_forms_index(path):
    """id -> normalized string, plus a compact nid per distinct normalized form."""
    id2norm = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            try:
                i = int(parts[0])
            except ValueError:
                continue
            id2norm[i] = parts[2]
    norm2nid = {}
    nid2norm = []
    id2nid = {}
    for i, s in id2norm.items():
        nid = norm2nid.get(s)
        if nid is None:
            nid = len(nid2norm)
            norm2nid[s] = nid
            nid2norm.append(s)
        id2nid[i] = nid
    return id2nid, nid2norm, norm2nid


def load_records_csv(path):
    meta = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pin = (row.get("pin") or "").strip()
            if not pin:
                continue
            try:
                split = int((row.get("split") or "").strip())
            except ValueError:
                split = -1
            meta[pin] = {
                "family": (row.get("family") or "").strip(),
                "panel":  (row.get("panel") or "").strip(),
                "lang":   (row.get("lang") or "").strip(),
                "split":  split,
            }
    return meta


def parse_ends(nums, T):
    """Return paragraph (start,end) flat half-open bounds, or None if unusable."""
    if not nums:
        return None
    if nums[-1] == T and all(nums[k] <= nums[k + 1] for k in range(len(nums) - 1)):
        bounds, prev = [], 0
        for e in nums:
            bounds.append((prev, e))
            prev = e
        return bounds
    if sum(nums) == T:
        bounds, prev = [], 0
        for c in nums:
            bounds.append((prev, prev + c))
            prev += c
        return bounds
    return None


def load_records_tsv(path, id2nid):
    """pin -> dict(nids, bounds, T, family, lang, split). Returns (recs, errors)."""
    recs = {}
    errors = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            t = line.split()
            if len(t) < 6:
                errors += 1
                continue
            pin, family, lang, split_s = t[0], t[1], t[2], t[3]
            try:
                n = int(t[4])
                nums = [int(x) for x in t[5:5 + n]]
                T = int(t[5 + n])
                ids = t[6 + n:6 + n + T]
            except (ValueError, IndexError):
                errors += 1
                continue
            if len(t) != 6 + n + T or len(ids) != T:
                errors += 1
                continue
            try:
                nids = array('i', (id2nid.get(int(x), -1) for x in ids))
            except ValueError:
                errors += 1
                continue
            if any(v < 0 for v in nids):      # an id with no normalized form
                errors += 1
                continue
            try:
                split = int(split_s)
            except ValueError:
                split = -1
            recs[pin] = {
                "nids": nids, "T": T, "n": n,
                "bounds": parse_ends(nums, T),
                "family": family, "lang": lang, "split": split,
            }
    return recs, errors


def load_forms(path):
    """pin -> {paragraph:int -> [written words]}."""
    forms = defaultdict(dict)
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            pin = parts[0].strip()
            try:
                para = int(parts[1])
            except ValueError:
                continue
            forms[pin][para] = parts[2:]
    return forms


# ----------------------------------------------------------------------------
# Model (global attestation) and the seam-splice metric
# ----------------------------------------------------------------------------
class Model:
    """Holds global within-paragraph adjacency statistics over normalized forms."""
    __slots__ = ("GC", "uni", "N", "MULT", "content", "succ")

    def __init__(self, GC, uni, N, MULT, content, succ):
        self.GC = GC            # bigramkey -> global count (within-paragraph adj.)
        self.uni = uni          # nid -> global unigram count
        self.N = N              # total within-paragraph adjacency tokens
        self.MULT = MULT        # packing multiplier (= number of distinct forms)
        self.content = content  # frozenset of content nids
        self.succ = succ        # content w1 -> set of content w2 with 1<=count<=C_MAX


def build_model(recs):
    GC = defaultdict(int)
    uni = defaultdict(int)
    N = 0
    MULT = 0
    for r in recs.values():
        for v in r["nids"]:
            if v + 1 > MULT:
                MULT = v + 1
    for r in recs.values():
        s = r["nids"]
        bounds = r["bounds"] or [(0, len(s))]
        for a, b in bounds:
            for i in range(a, b):
                uni[s[i]] += 1
            for i in range(a + 1, b):
                GC[s[i - 1] * MULT + s[i]] += 1
                N += 1
    content = frozenset(w for w, c in uni.items() if c <= U_MAX)
    succ = defaultdict(set)
    for key, c in GC.items():
        if 1 <= c <= C_MAX:
            w1, w2 = divmod(key, MULT)
            if w1 in content and w2 in content:
                succ[w1].add(w2)
    return Model(dict(GC), dict(uni), N, MULT, content, dict(succ))


def pack_local(m, records):
    """Within-paragraph adjacency counts of the given source RECORD dicts, matching
    build_model's definition, so that GC[key] - sub[key] is the true elsewhere count."""
    sub = defaultdict(int)
    for r in records:
        s = r["nids"]
        for a, b in (r["bounds"] or [(0, len(s))]):
            for i in range(a + 1, b):
                sub[s[i - 1] * m.MULT + s[i]] += 1
    return sub


def run_weights(m, s, sub):
    """leftW[i] / rightW[i]: weighted length of the maximal attested-ELSEWHERE
    adjacency run ending at / starting at position i (0 if the local bigram is
    not attested outside the excluded sources)."""
    L = len(s)
    leftW = [0.0] * L
    rightW = [0.0] * L
    GC, N, MULT = m.GC, m.N, m.MULT
    for i in range(1, L):
        key = s[i - 1] * MULT + s[i]
        c = GC.get(key, 0) - sub.get(key, 0)
        leftW[i] = leftW[i - 1] + math.log2(N / c) if c > 0 else 0.0
    for b in range(L - 2, -1, -1):
        key = s[b] * MULT + s[b + 1]
        c = GC.get(key, 0) - sub.get(key, 0)
        rightW[b] = rightW[b + 1] + math.log2(N / c) if c > 0 else 0.0
    return leftW, rightW


def seam_score(m, first, second, sub):
    """Best single splice: suffix of `first` + prefix of `second`, scored by the
    weighted attested-elsewhere run crossing the seam, with a rare/content seam.
    Returns (best_score, (w1,w2) or None, evaluations, capped?)."""
    leftW, _ = run_weights(m, first, sub)
    _, rightW = run_weights(m, second, sub)
    maxL = {}
    for i, w in enumerate(first):
        if w in m.content:
            v = leftW[i]
            if v > maxL.get(w, -1.0):
                maxL[w] = v
    maxR = {}
    for b, w in enumerate(second):
        if w in m.content:
            v = rightW[b]
            if v > maxR.get(w, -1.0):
                maxR[w] = v
    GC, N, MULT, succ = m.GC, m.N, m.MULT, m.succ
    best, bw, ev, capped = 0.0, None, 0, False
    for w1 in sorted(maxL):                      # sorted -> deterministic
        sc = succ.get(w1)
        if not sc:
            continue
        lv = maxL[w1]
        for w2 in sc:
            rr = maxR.get(w2)
            if rr is None:
                continue
            ev += 1
            if ev > PAIR_BUDGET:
                capped = True
                return best, bw, ev, capped
            key = w1 * MULT + w2
            c = GC.get(key, 0) - sub.get(key, 0)
            if c <= 0:
                continue
            val = lv + math.log2(N / c) + rr
            if val > best:
                best, bw = val, (w1, w2)
    return best, bw, ev, capped


# ----------------------------------------------------------------------------
# Self-test on a synthetic model (must pass every run)
# ----------------------------------------------------------------------------
def self_test():
    """Plant a continuous sentence in 'other' records; confirm the true splice of
    its two halves outscores a scrambled splice."""
    sent = [10, 11, 12, 13, 14, 15, 16, 17]      # the continuous passage
    seqs = {"X0": [20, 21, 22, 23], "X1": [24, 25, 26, 27],
            "X2": list(sent),        # donor we split
            "X3": list(sent),        # same passage in another record -> attested elsewhere
            "X4": [30, 31, 40, 50, 60, 70]}
    recs = {}
    for k, s in seqs.items():
        recs[k] = {"nids": array('i', s), "T": len(s), "n": 1,
                   "bounds": [(0, len(s))], "family": "f" + k,
                   "lang": "ar", "split": 0}
    m = build_model(recs)
    donor_sub = pack_local(m, [recs["X2"]])      # subtract donor's own adjacencies
    first, second = array('i', sent[:4]), array('i', sent[4:])
    good, _, _, _ = seam_score(m, first, second, donor_sub)       # true order
    bad, _, _, _ = seam_score(m, second, first, donor_sub)        # reversed
    return good > bad and good > 0.0


# ----------------------------------------------------------------------------
# Census of analogous "gather two writings into one" instructions
# ----------------------------------------------------------------------------
def any_stem(word, stems):
    return any(st in word for st in stems)


def census(nid2norm, recs):
    rows = []
    for pin in sorted(recs):
        r = recs[pin]
        if r.get("panel") not in CENSUS_PANELS:
            continue
        s, bounds = r["nids"], (r["bounds"] or [(0, len(r["nids"]))])
        for p, (a, b) in enumerate(bounds, start=1):
            words = [nid2norm[v] for v in s[a:b]]
            pos_w = [i for i, w in enumerate(words) if any_stem(w, STEM_WRITING)]
            pos_c = [i for i, w in enumerate(words) if any_stem(w, STEM_COMBINE)]
            pos_n = [i for i, w in enumerate(words) if w in TOK_NUMBER]
            if not (pos_w and pos_c and pos_n):
                continue
            # the three cue classes must fall within one CO_WINDOW span
            hit = None
            for iw in pos_w:
                for ic in pos_c:
                    for ino in pos_n:
                        span = max(iw, ic, ino) - min(iw, ic, ino)
                        if span <= CO_WINDOW:
                            hit = (iw, ic, ino, span)
                            break
                    if hit:
                        break
                if hit:
                    break
            if not hit:
                continue
            imper = any(any_stem(w, STEM_IMPER) for w in words)
            rows.append({
                "pin": pin, "paragraph": p, "panel": r.get("panel"),
                "family": r["family"], "split": r["split"],
                "span": hit[3], "imperative": imper,
                "exposed_family": pin in EXPOSED_PINS,
                "writing_at": hit[0], "combine_at": hit[1], "number_at": hit[2],
            })
    return rows


# ----------------------------------------------------------------------------
# Record pools and matched sampling
# ----------------------------------------------------------------------------
def attach_panels(recs, meta):
    for pin, r in recs.items():
        mt = meta.get(pin)
        if mt:
            r["panel"] = mt["panel"] or None
            if r["split"] < 0:
                r["split"] = mt["split"]
            if not r["lang"] or r["lang"] == "-":
                r["lang"] = mt["lang"]
        else:
            r["panel"] = None


def eligible(recs, splits):
    out = []
    exfam = {recs[p]["family"] for p in EXPOSED_PINS if p in recs}
    for pin, r in recs.items():
        if pin in EXPOSED_PINS or r["family"] in exfam:
            continue
        if r.get("panel") not in CENSUS_PANELS:
            continue
        if r["split"] not in splits:
            continue
        if not (LEN_MIN <= r["T"] <= LEN_MAX):
            continue
        out.append(pin)
    out.sort()
    return out


def planted_sensitivity(m, recs, pool, rng):
    """Split a donor record mid-text at a content/content adjacency, rejoin, and
    check the true seam versus a decoy join to an unrelated record."""
    recov = []
    if len(pool) < 2:
        return recov
    for _ in range(min(N_DONORS, len(pool))):
        dp = rng.choice(pool)
        s = recs[dp]["nids"]
        if len(s) < 2 * EDGE_GUARD + 4:
            continue
        cands = [t for t in range(EDGE_GUARD, len(s) - EDGE_GUARD)
                 if s[t - 1] in m.content and s[t] in m.content]
        if not cands:
            continue
        t = rng.choice(cands)
        P, Q = s[:t], s[t:]
        sub = pack_local(m, [recs[dp]])
        leftW, _ = run_weights(m, P, sub)
        _, rightW = run_weights(m, Q, sub)
        key = s[t - 1] * m.MULT + s[t]
        c = m.GC.get(key, 0) - sub.get(key, 0)
        wseam = math.log2(m.N / c) if c > 0 else 0.0
        true_score = leftW[-1] + wseam + rightW[0]
        best_self, _, _, _ = seam_score(m, P, Q, sub)
        dq = rng.choice(pool)
        while dq == dp:
            dq = rng.choice(pool)
        subd = pack_local(m, [recs[dp], recs[dq]])
        decoy, _, _, _ = seam_score(m, P, recs[dq]["nids"], subd)
        recov.append({"donor": dp, "true": true_score, "best_self": best_self,
                      "decoy": decoy, "seam_attested": c > 0,
                      "recovered": abs(best_self - true_score) < 1e-9})
    return recov


def ordinary_null(m, recs, pool, rng, n):
    scores, capped = [], 0
    pool = list(pool)
    tries = 0
    while len(scores) < n and tries < n * 20 and len(pool) >= 2:
        tries += 1
        a = rng.choice(pool)
        b = rng.choice(pool)
        if a == b:
            continue
        ra, rb = recs[a], recs[b]
        if ra["lang"] != rb["lang"]:
            continue
        lo, hi = sorted((ra["T"], rb["T"]))
        if hi > LEN_RATIO * lo:
            continue
        sub = pack_local(m, [ra, rb])
        best, _, _, cap = seam_score(m, ra["nids"], rb["nids"], sub)
        if cap:
            capped += 1
        scores.append(best)
    scores.sort()
    return scores, capped


def pct(sorted_scores, q):
    if not sorted_scores:
        return None
    k = max(0, min(len(sorted_scores) - 1, int(round(q * (len(sorted_scores) - 1)))))
    return sorted_scores[k]


def percentile_of(sorted_scores, v):
    if not sorted_scores:
        return None
    below = sum(1 for x in sorted_scores if x < v)
    return below / len(sorted_scores)


# ----------------------------------------------------------------------------
# Blind reading packet (coordinates only; written forms shown by --read)
# ----------------------------------------------------------------------------
def flat_to_para(bounds, idx):
    for p, (a, b) in enumerate(bounds, start=1):
        if a <= idx < b:
            return p, idx - a
    return None, None


def seam_window(recs, first_pin, second_pin, bw, m):
    """Build a coordinate list for the short passage around the scored seam (the
    occurrences of the seam words that carry the maximal runs), or None."""
    if bw is None:
        return None
    fr, se = recs[first_pin], recs[second_pin]
    sub = pack_local(m, [fr, se])
    leftW, _ = run_weights(m, fr["nids"], sub)
    _, rightW = run_weights(m, se["nids"], sub)
    fi = [i for i, w in enumerate(fr["nids"]) if w == bw[0]]
    si = [b for b, w in enumerate(se["nids"]) if w == bw[1]]
    if not fi or not si:
        return None
    i0 = max(fi, key=lambda i: leftW[i])
    b0 = max(si, key=lambda b: rightW[b])
    coords = []
    fb = fr["bounds"] or [(0, len(fr["nids"]))]
    sb = se["bounds"] or [(0, len(se["nids"]))]
    for i in range(max(0, i0 - PACKET_WIN + 1), i0 + 1):
        p, j = flat_to_para(fb, i)
        coords.append([first_pin, p, j])
    for b in range(b0, min(len(se["nids"]), b0 + PACKET_WIN)):
        p, j = flat_to_para(sb, b)
        coords.append([second_pin, p, j])
    return coords


def build_packet(recs, m, exposed_item, census_rows, null_pairs, rng):
    """A fixed shuffled mix: exposed-pair seam, census paragraphs, ordinary-pair
    seams (controls), each as coordinate lists. No labels, no scores saved."""
    items = []
    if exposed_item:
        items.append({"kind": "focus", "coords": exposed_item})
    for row in census_rows[:PACKET_MAX // 2]:
        r = recs[row["pin"]]
        b = r["bounds"] or [(0, len(r["nids"]))]
        a, e = b[row["paragraph"] - 1]
        coords = [[row["pin"], row["paragraph"], j] for j in range(e - a)][:2 * PACKET_WIN]
        items.append({"kind": "census", "coords": coords})
    for (pa, pb, bw) in null_pairs:
        w = seam_window(recs, pa, pb, bw, m)
        if w:
            items.append({"kind": "control", "coords": w})
    rng.shuffle(items)
    return items[:PACKET_MAX]


def read_packet(RAW, OUT):
    """Print the written forms of each packet item in order. Hide pins. Save nothing."""
    pkt_path = os.path.join(OUT, "packets", "packet.json")
    if not os.path.exists(pkt_path):
        die("no packet at %s (run without --read first)" % pkt_path)
    forms = load_forms(os.path.join(RAW, "forms.tsv"))
    with open(pkt_path, encoding="utf-8") as f:
        items = json.load(f)
    for n, item in enumerate(items, start=1):
        words = []
        for pin, para, j in item["coords"]:
            w = forms.get(pin, {}).get(para, [])
            words.append(w[j] if 0 <= j < len(w) else "??")
        sys.stdout.write("### item %d\n%s\n\n" % (n, " ".join(words)))


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    argv = sys.argv[1:]
    flags = {a for a in argv if a.startswith("--")}
    pos = [a for a in argv if not a.startswith("--")]
    if len(pos) < 2:
        die("usage: python3 -B read.py RAW OUT [--read]")
    RAW, OUT = pos[0], pos[1]

    if "--read" in flags:
        read_packet(RAW, OUT)
        return

    if os.path.exists(OUT) and os.listdir(OUT):
        die("OUT already holds results: %s (use a fresh directory)" % OUT)
    for sub in ("", "dev", "holdout", "census", "exposed", "packets"):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)

    paths = {k: os.path.join(RAW, k) for k in
             ("forms.tsv", "forms-index.tsv", "records.csv", "records.tsv", "catalog.csv")}
    for k in ("forms.tsv", "forms-index.tsv", "records.csv", "records.tsv"):
        if not os.path.exists(paths[k]):
            die("missing required input: %s" % paths[k])

    summary = {"inputs": {}, "frozen": {
        "U_MAX": U_MAX, "C_MAX": C_MAX, "CO_WINDOW": CO_WINDOW,
        "LEN_MIN": LEN_MIN, "LEN_MAX": LEN_MAX, "LEN_RATIO": LEN_RATIO,
        "N_DONORS": N_DONORS, "N_PAIRS": N_PAIRS, "SEED": SEED,
        "MIN_ANALOG": MIN_ANALOG, "exposed_pins": sorted(EXPOSED_PINS)}}

    for k, p in paths.items():
        if os.path.exists(p):
            summary["inputs"][k] = {"sha256": sha256(p), "bytes": os.path.getsize(p)}

    summary["self_check"] = bool(self_test())
    if not summary["self_check"]:
        summary["answer"] = "self_check_failed"
        with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2, sort_keys=True)
        die("self_check_failed: seam metric did not recover the planted sentence", 1)

    id2nid, nid2norm, _ = load_forms_index(paths["forms-index.tsv"])
    meta = load_records_csv(paths["records.csv"])
    recs, rec_errors = load_records_tsv(paths["records.tsv"], id2nid)
    attach_panels(recs, meta)
    forms = load_forms(paths["forms.tsv"])

    # written-form line-up check (needed only for packet display fidelity)
    not_lined = 0
    for pin, r in recs.items():
        b = r["bounds"]
        if not b:
            not_lined += 1
            continue
        fp = forms.get(pin, {})
        ok = True
        for p, (a, e) in enumerate(b, start=1):
            if len(fp.get(p, [])) != (e - a):
                ok = False
                break
        if not ok:
            not_lined += 1

    summary["counts"] = {
        "records": len(recs), "record_parse_errors": rec_errors,
        "distinct_normalized_forms": len(nid2norm),
        "records_where_written_forms_do_not_line_up": not_lined,
    }
    if len(recs) == 0:
        summary["answer"] = "inputs_inconsistent"
        with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2, sort_keys=True)
        die("inputs_inconsistent: no usable records parsed", 1)

    m = build_model(recs)
    summary["model"] = {"within_paragraph_adjacencies": m.N,
                        "content_forms": len(m.content),
                        "informative_seam_heads": len(m.succ)}

    # ---- census (premise test) -------------------------------------------
    rows = census(nid2norm, recs)
    with open(os.path.join(OUT, "census", "instructions.tsv"), "w", encoding="utf-8") as f:
        f.write("pin\tparagraph\tpanel\tfamily\tsplit\tspan\timperative\texposed_family\n")
        for r in rows:
            f.write("%s\t%d\t%s\t%s\t%s\t%d\t%s\t%s\n" % (
                r["pin"], r["paragraph"], r["panel"], r["family"], r["split"],
                r["span"], r["imperative"], r["exposed_family"]))
    analog = [r for r in rows if not r["exposed_family"]]
    summary["census"] = {
        "total_instruction_paragraphs": len(rows),
        "in_exposed_families": sum(1 for r in rows if r["exposed_family"]),
        "analogous_non_exposed": len(analog),
        "analogous_with_imperative": sum(1 for r in analog if r["imperative"]),
        "distinct_analogous_families": len({r["family"] for r in analog}),
    }

    rng = random.Random(SEED)

    # ---- positive sensitivity (power) ------------------------------------
    dev_pool = eligible(recs, DEV_SPLITS)
    recov = planted_sensitivity(m, recs, dev_pool, rng)
    true_scores = sorted(x["true"] for x in recov)
    decoy_scores = sorted(x["decoy"] for x in recov)
    with open(os.path.join(OUT, "dev", "planted.tsv"), "w", encoding="utf-8") as f:
        f.write("donor\ttrue\tbest_self\tdecoy\tseam_attested\trecovered\n")
        for x in recov:
            f.write("%s\t%.4f\t%.4f\t%.4f\t%s\t%s\n" % (
                x["donor"], x["true"], x["best_self"], x["decoy"],
                x["seam_attested"], x["recovered"]))

    # ---- ordinary-pair null ----------------------------------------------
    dev_null, dcap = ordinary_null(m, recs, dev_pool, rng, N_PAIRS)
    hold_pool = eligible(recs, HOLDOUT_SPLITS)
    hold_null, hcap = ordinary_null(m, recs, hold_pool, rng, N_PAIRS)
    for name, data, cap in (("dev", dev_null, dcap), ("holdout", hold_null, hcap)):
        with open(os.path.join(OUT, name, "null_scores.tsv"), "w", encoding="utf-8") as f:
            f.write("rank\tbest_seam\n")
            for i, v in enumerate(data):
                f.write("%d\t%.4f\n" % (i, v))

    beat = (pct(dev_null, 0.95) if dev_null else None)
    positives_informative = bool(
        true_scores and dev_null and
        pct(true_scores, 0.5) is not None and beat is not None and
        pct(true_scores, 0.5) > beat)

    summary["positive_sensitivity"] = {
        "donors_used": len(recov),
        "true_median": pct(true_scores, 0.5),
        "decoy_median": pct(decoy_scores, 0.5),
        "null_p95_dev": beat,
        "recovered_fraction": (sum(1 for x in recov if x["recovered"]) / len(recov)
                               if recov else None),
        "positives_informative": positives_informative,
        "budget_capped_dev": dcap, "budget_capped_holdout": hcap,
    }
    summary["null"] = {
        "dev_n": len(dev_null), "holdout_n": len(hold_null),
        "holdout_p95": pct(hold_null, 0.95),
        "holdout_p99": pct(hold_null, 0.99),
        "holdout_max": (hold_null[-1] if hold_null else None),
    }

    # ---- held-out exposed pair (LEAD ONLY) -------------------------------
    exposed_item = None
    control_pairs = []
    if "BH00085" in recs and "BH00018" in recs:
        X, Y = recs["BH00085"], recs["BH00018"]
        sub = pack_local(m, [X, Y])
        s_xy, bw_xy, _, _ = seam_score(m, X["nids"], Y["nids"], sub)
        s_yx, bw_yx, _, _ = seam_score(m, Y["nids"], X["nids"], sub)
        if s_xy >= s_yx:
            best_score, order, bw = s_xy, ("BH00085", "BH00018"), bw_xy
        else:
            best_score, order, bw = s_yx, ("BH00018", "BH00085"), bw_yx
        exposed_item = seam_window(recs, order[0], order[1], bw, m)
        summary["exposed_pair"] = {
            "order": list(order), "best_seam": best_score,
            "percentile_vs_holdout_null": percentile_of(hold_null, best_score),
            "note": "HELD OUT. A lead for human reading only; never counted as "
                    "confirmation of the rule.",
        }
        with open(os.path.join(OUT, "exposed", "seam.json"), "w", encoding="utf-8") as f:
            json.dump(summary["exposed_pair"], f, ensure_ascii=False, indent=2)
    else:
        summary["exposed_pair"] = {"present": False}

    # gather a few control seams (with their bw) for the blind packet
    for a, b in zip(hold_pool[0::2], hold_pool[1::2]):
        if len(control_pairs) >= PACKET_MAX // 2:
            break
        ra, rb = recs[a], recs[b]
        if ra["lang"] != rb["lang"]:
            continue
        lo, hi = sorted((ra["T"], rb["T"]))
        if hi > LEN_RATIO * lo:
            continue
        sub = pack_local(m, [ra, rb])
        _, bw, _, _ = seam_score(m, ra["nids"], rb["nids"], sub)
        if bw:
            control_pairs.append((a, b, bw))

    packet = build_packet(recs, m, exposed_item, analog, control_pairs, rng)
    with open(os.path.join(OUT, "packets", "packet.json"), "w", encoding="utf-8") as f:
        json.dump(packet, f, ensure_ascii=False, indent=2)
    with open(os.path.join(OUT, "packets", "marks.tsv"), "w", encoding="utf-8") as f:
        f.write("item\tis_continuation_0_3\twhich_text_if_any\tnotes\n")
        for i in range(len(packet)):
            f.write("%d\t\t\t\n" % (i + 1))

    # ---- decision (frozen) -----------------------------------------------
    premise_met = (summary["census"]["analogous_non_exposed"] >= MIN_ANALOG)
    exp = summary.get("exposed_pair", {})
    exp_excess = (exp.get("percentile_vs_holdout_null") is not None and
                  exp["percentile_vs_holdout_null"] >= 0.99)
    if not positives_informative:
        summary["answer"] = "UNDERPOWERED"
    elif not premise_met:
        summary["answer"] = "PREMISE_UNMET"
    elif exp_excess:
        summary["answer"] = "LEAD_TO_READ"
    else:
        summary["answer"] = "NOT_SHOWN"
    summary["decision"] = {
        "premise_met_analogous_instructions": premise_met,
        "positives_informative": positives_informative,
        "exposed_pair_exceeds_p99_null": exp_excess,
        "explanation": {
            "UNDERPOWERED": "planted continuations did not separate from controls; "
                            "the metric cannot test the rule on this corpus.",
            "PREMISE_UNMET": "fewer than MIN_ANALOG analogous (non-exposed) combine-"
                             "two-writings instructions; the rule cannot be tested "
                             "on analogous examples. See census/instructions.tsv and "
                             "read.md for the premise that must be satisfied first.",
            "NOT_SHOWN": "metric has power and instructions recur, but no pair "
                         "(including the held-out exposed one) exceeds the ordinary-"
                         "pair null; this supports the bibliographic-binding default.",
            "LEAD_TO_READ": "the held-out exposed pair exceeds the p99 null; this is "
                            "a LEAD for the blind packet only. Generalization still "
                            "requires human-confirmed analogous pairs (census).",
        }[summary["answer"]],
    }

    with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2, sort_keys=True)
    sys.stdout.write("answer=%s  (see %s/summary.json)\n" %
                     (summary["answer"], OUT))


if __name__ == "__main__":
    main()
