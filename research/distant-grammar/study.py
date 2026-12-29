#!/usr/bin/env python3
"""Non-local syntactic-coherence study of the fixed word-selection paths.

Run by the supervised runner as:  python3 -B study.py RAW OUT

This program is self-contained (Python 3.9 standard library only), performs no
network access and starts no subprocess. It:

  1. loads RAW/{records.csv, forms-index.tsv, records.tsv, forms.tsv};
  2. trains a distance-banded, directional association model ONLY on
     'Abdu'l-Baha (AB) records outside the withheld fifth (split != 0);
  3. measures held-out sensitivity on AB split 0 (never trained on);
  4. loads and validates RAW/sites.csv.gz (sites-sample.csv layout) against the
     declared steps and the one-based-from-base continuous frame;
  5. scores the FIRST TWELVE words of each path (the six after are never
     scored or shown); runs the three permutation controls for 999 trials each
     and ranks the actual leader against the per-trial maxima;
  6. freezes a shortlist and an uncertainty interval without using any reading;
  7. writes the deliverables to OUT (summary.json, coordinates.csv, key.json,
     cards.json, withheld.json and the long-result panel).

No candidate or control result is invented: every number written to OUT is
computed here from RAW. Steps that depend on files not present in RAW are
recorded as skipped rather than fabricated.

The measure is deliberately different from the old adjacency-only ranker
(order.hpp / train.cpp): associations are resolved into three distance bands
over the reading sequence (not only adjacency), the views are ordered/directional
so the score reacts to word order and to relations that skip words, and the
combiner integrates every position from BOTH sides (a word pulled in from only
one side is not counted as integrated), so a single dangling word caps the score.
"""

import sys, os, json, gzip, csv, math, hashlib, random
from array import array

VERSION = "nonlocal-coherence/conditional-v1"

# ---- fixed model configuration (documented in plan.md; not tuned to a target)
WBLOCK = 12                      # training block / scoring window length
TRIALS = 999                     # control trials per method (plan: 999)
ALPHA = 0.5                      # additive smoothing on observed counts
MINCOUNT = 3                     # prune associations seen fewer than this
ZCLAMP = 300                     # clamp on scaled log-ratio
VIEW_W = (2, 1, 2)               # weights for views tail->head, head->head, id->head
BANDS = 3                        # distance bands: 0:d=1, 1:d in 2..3, 2:d in 4..11
IDBITS = 21                      # max code bits per side in the packed key
MASK = (1 << IDBITS) - 1
NEG = -10 ** 9

# held-out sensitivity sampling (bounded, reproducible)
HELDOUT_WINDOWS = 5000
HELDOUT_SEED = 20240101

# restricted "noticed" starts from paragraphs-plan.md (reported separately)
NOTICED = (("BB00005", 88814), ("BH01964", 123))


def band_of(d):
    return 0 if d == 1 else (1 if d <= 3 else 2)


# precomputed ordered slot-pairs with their band
PAIRS = tuple((p, q, band_of(q - p))
              for p in range(WBLOCK) for q in range(p + 1, WBLOCK))


def check(cond, msg):
    if not cond:
        raise RuntimeError(msg)


# --------------------------------------------------------------------------
# hashing helpers (controls and anonymous labelling)
# --------------------------------------------------------------------------
def _h(s):
    return hashlib.sha256(s.encode("utf-8")).digest()


def _hint(s):
    return int.from_bytes(_h(s), "big")


def perm_for(method, trial):
    """Permutation of 0..11: indices sorted by SHA-256 of
    'new-paragraphs-v1/m/j/i' (paragraphs-plan.md 'Checks before seeing words')."""
    keyed = sorted(range(WBLOCK),
                   key=lambda i: _h("new-paragraphs-v1/%s/%d/%d" % (method, trial, i)))
    return tuple(keyed)


# --------------------------------------------------------------------------
# loading RAW
# --------------------------------------------------------------------------
def load_records_csv(raw):
    meta = {}
    with open(os.path.join(raw, "records.csv"), encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            meta[row["pin"]] = {
                "family": row["family"], "panel": row["panel"], "lang": row["lang"],
                "split": int(row["split"]), "words": int(row["words"]),
                "paragraphs": int(row["paragraphs"]), "unknown": int(row["unknown"]),
            }
    check(bool(meta), "records.csv empty")
    return meta


def load_forms_index(raw):
    """id -> (code0=id, code1=head bigram code, code2=tail bigram code).
    Returns parallel arrays indexed by form id, plus the normalized strings
    (needed only for optional diagnostics)."""
    rows = []
    maxid = 0
    with open(os.path.join(raw, "forms-index.tsv"), encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            check(len(parts) >= 3, "bad forms-index row")
            fid = int(parts[0]); abj = int(parts[1]); norm = parts[2]
            rows.append((fid, abj, norm))
            if fid > maxid:
                maxid = fid
    check(maxid < (1 << IDBITS), "form id exceeds packed key capacity")
    code1 = array('i', [0]) * (maxid + 1)
    code2 = array('i', [0]) * (maxid + 1)
    bigram = {"": 0}

    def bg(s):
        c = bigram.get(s)
        if c is None:
            c = len(bigram)
            bigram[s] = c
        return c

    for fid, _abj, norm in rows:
        head = norm[:2]
        tail = norm[-2:] if len(norm) >= 2 else norm
        code1[fid] = bg(head)
        code2[fid] = bg(tail)
    check(len(bigram) < (1 << IDBITS), "bigram space exceeds packed key capacity")
    return code1, code2, maxid


def load_records_tsv(raw):
    """pin -> (ends array, words array of form ids). Space delimited.
    Also returns {pin: split} taken from column 4 (authoritative for the
    token stream) and total token count."""
    books = {}
    splits = {}
    total = 0
    with open(os.path.join(raw, "records.tsv"), encoding="utf-8") as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            pin = t[0]
            splits[pin] = int(t[3])
            k = 4
            n = int(t[k]); k += 1
            ends = array('i', (int(x) for x in t[k:k + n])); k += n
            tot = int(t[k]); k += 1
            ids = array('i', (int(x) for x in t[k:k + tot])); k += tot
            check(len(ids) == tot, "record %s token count mismatch" % pin)
            check((n == 0 and tot == 0) or (n > 0 and ends[-1] == tot),
                  "record %s paragraph ends inconsistent" % pin)
            books[pin] = (ends, ids)
            total += tot
    check(bool(books), "records.tsv empty")
    return books, total, splits


# --------------------------------------------------------------------------
# codes for a form id
# --------------------------------------------------------------------------
def make_coder(code1, code2):
    def codes_of(fid):
        if fid <= 0 or fid >= len(code1):
            return (0, 0, 0)
        return (fid, code1[fid], code2[fid])
    return codes_of


# --------------------------------------------------------------------------
# training: distance-banded directional association, AB split != 0
# --------------------------------------------------------------------------
def train(books, code1, code2):
    """Train on the supplied AB blocks. Keep directed counts within each block."""
    obs = {}
    population = {}
    nblocks = 0

    def pk(band, view, a, b):
        return ((band * 3 + view) << (2 * IDBITS)) | ((a & MASK) << IDBITS) | (b & MASK)

    # The caller supplies only eligible books (AB, split != 0); iterate all given.
    for pin, (ends, ids) in books.items():
        nfull = (len(ids) // WBLOCK) * WBLOCK
        for s in range(0, nfull, WBLOCK):
            nblocks += 1
            c0 = [0] * WBLOCK; c1 = [0] * WBLOCK; c2 = [0] * WBLOCK
            for j in range(WBLOCK):
                fid = ids[s + j]
                c0[j] = fid
                c1[j] = code1[fid] if 0 <= fid < len(code1) else 0
                c2[j] = code2[fid] if 0 <= fid < len(code2) else 0
            # observed ordered band pairs
            for (p, q, band) in PAIRS:
                h = c1[q]
                k0 = pk(band, 0, c2[p], h); obs[k0] = obs.get(k0, 0) + 1
                k1 = pk(band, 1, c1[p], h); obs[k1] = obs.get(k1, 0) + 1
                k2 = pk(band, 2, c0[p], h); obs[k2] = obs.get(k2, 0) + 1
            # Count every ordered pair of DIFFERENT positions. Repeated
            # tokens are separate occurrences. Exclude the diagonal.
            for p in range(WBLOCK):
                for q in range(WBLOCK):
                    if p == q:
                        continue
                    for view,a in enumerate((c2[p],c1[p],c0[p])):
                        k = pk(0,view,a,c1[q])
                        population[k] = population.get(k,0) + 1
    return obs, population, nblocks


def conditional_mean(pool_count, band):
    return pool_count * (11, 19, 36)[band] / 132.0


def finalize_assoc(obs, population):
    """Use the exact expectation given each block's multiset of words."""
    assoc = {}
    kept = 0
    for k, o in obs.items():
        if o < MINCOUNT:
            continue
        band = k >> (2 * IDBITS)
        view = band % 3
        band //= 3
        a = (k >> IDBITS) & MASK
        b = k & MASK
        pool_key = (view << (2 * IDBITS)) | (a << IDBITS) | b
        exp = conditional_mean(population[pool_key], band)
        z = int(round(100.0 * math.log((o + ALPHA) / (exp + ALPHA))))
        if z > ZCLAMP:
            z = ZCLAMP
        elif z < -ZCLAMP:
            z = -ZCLAMP
        if z != 0:
            assoc[k] = z
            kept += 1
    return assoc, kept


# --------------------------------------------------------------------------
# the measure
# --------------------------------------------------------------------------
def _pair_value(assoc, band, cp, h):
    # key must match pk() in train(): ((band*3+view)<<2*IDBITS) | (left<<IDBITS) | right
    g = assoc.get
    b3 = band * 3
    hh = h & MASK
    sh = 2 * IDBITS
    return (VIEW_W[0] * g((b3 << sh) | ((cp[2] & MASK) << IDBITS) | hh, 0)
            + VIEW_W[1] * g(((b3 + 1) << sh) | ((cp[1] & MASK) << IDBITS) | hh, 0)
            + VIEW_W[2] * g(((b3 + 2) << sh) | ((cp[0] & MASK) << IDBITS) | hh, 0))


def amat_from_codes(assoc, codes):
    a = [[0] * WBLOCK for _ in range(WBLOCK)]
    for (p, q, band) in PAIRS:
        a[p][q] = _pair_value(assoc, band, codes[p], codes[q][1])
    return a


def combine12(a):
    """Robust, two-sided, non-local combiner. Returns an int.

    For each position take the top-1 + half-of-top-2 association to any later
    word (forward strength) and to any earlier word (backward strength). A word's
    integration is the minimum of the two -- a word attached on only one side is
    not integrated. The sentence score reuses the validated robust shape of the
    old ranker (sum of integrations minus the two largest, plus the worst
    sliding triple) so that one dangling position caps the score."""
    F = [0] * WBLOCK
    B = [0] * WBLOCK
    for i in range(WBLOCK):
        row = a[i]
        t1 = NEG; t2 = NEG
        for q in range(i + 1, WBLOCK):
            v = row[q]
            if v > t1:
                t2 = t1; t1 = v
            elif v > t2:
                t2 = v
        f1 = t1 if t1 > NEG else 0
        f2 = t2 if t2 > NEG else 0
        F[i] = f1 + (f2 // 2)
    for j in range(WBLOCK):
        t1 = NEG; t2 = NEG
        for p in range(j):
            v = a[p][j]
            if v > t1:
                t2 = t1; t1 = v
            elif v > t2:
                t2 = v
        b1 = t1 if t1 > NEG else 0
        b2 = t2 if t2 > NEG else 0
        B[j] = b1 + (b2 // 2)
    integ = [0] * WBLOCK
    integ[0] = F[0]
    integ[WBLOCK - 1] = B[WBLOCK - 1]
    for k in range(1, WBLOCK - 1):
        integ[k] = F[k] if F[k] < B[k] else B[k]
    total = sum(integ)
    # two largest
    a1 = NEG; a2 = NEG
    for v in integ:
        if v > a1:
            a2 = a1; a1 = v
        elif v > a2:
            a2 = v
    worst = 1 << 60
    for k in range(2, WBLOCK):
        w = integ[k - 2] + integ[k - 1] + integ[k]
        if w < worst:
            worst = w
    return total - a1 - a2 + worst


def score_codes(assoc, codes):
    return combine12(amat_from_codes(assoc, codes))


# --------------------------------------------------------------------------
# held-out sensitivity on AB split 0
# --------------------------------------------------------------------------
def heldout_sensitivity(assoc, books, splits, codes_of):
    rng = random.Random(HELDOUT_SEED)
    windows = []
    ab0 = [pin for pin in books
           if pin[:2] == "AB" and splits.get(pin, -1) == 0 and len(books[pin][1]) >= WBLOCK]
    ab0.sort()
    if not ab0:
        return {"status": "no AB split-0 records", "n": 0}
    # collect consecutive windows
    for pin in ab0:
        ids = books[pin][1]
        for s in range(0, len(ids) - WBLOCK + 1, WBLOCK):
            windows.append((pin, s))
    rng.shuffle(windows)
    windows = windows[:HELDOUT_WINDOWS]
    if len(windows) < 10:
        return {"status": "too few windows", "n": len(windows)}

    def codes_at(pin, s):
        ids = books[pin][1]
        return [codes_of(ids[s + j]) for j in range(WBLOCK)]

    wins_shuffle = 0; ties_shuffle = 0
    wins_splice = 0; ties_splice = 0
    n = len(windows)
    real_scores = []
    for idx, (pin, s) in enumerate(windows):
        real = codes_at(pin, s)
        rs = score_codes(assoc, real)
        real_scores.append(rs)
        # (a) same-word shuffle
        perm = list(range(WBLOCK)); rng.shuffle(perm)
        shuf = [real[p] for p in perm]
        ss = score_codes(assoc, shuf)
        if rs > ss:
            wins_shuffle += 1
        elif rs == ss:
            ties_shuffle += 1
        # (b) spliced window faking a non-local join: first 6 here, last 6 from
        #     a different window
        pin2, s2 = windows[(idx + n // 2) % n]
        other = codes_at(pin2, s2)
        spliced = real[:6] + other[6:]
        sp = score_codes(assoc, spliced)
        if rs > sp:
            wins_splice += 1
        elif rs == sp:
            ties_splice += 1
    return {
        "status": "ok", "n": n,
        "paired_win_vs_shuffle": (wins_shuffle + 0.5 * ties_shuffle) / n,
        "paired_win_vs_splice": (wins_splice + 0.5 * ties_splice) / n,
        "real_score_mean": sum(real_scores) / n,
    }


# --------------------------------------------------------------------------
# sites: load + validate
# --------------------------------------------------------------------------
def _ints(s):
    return [int(x) for x in s.split()] if s.strip() else []


def load_sites(raw, books, meta):
    path = os.path.join(raw, "sites.csv.gz")
    sites = []
    invalid = []
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sid = int(row["id"])
            target = row["target"]
            paragraph = int(row["paragraph"])
            base = int(row["base"])
            size = int(row["size"])
            source = row["source"]
            start = int(row["start"])
            positions = _ints(row["positions"])
            steps = _ints(row["steps"])
            continuous = _ints(row["continuous"])
            reasons = []
            # structural validity
            if len(steps) < WBLOCK or len(continuous) < WBLOCK:
                reasons.append("short")
            else:
                cum = []
                acc = 0
                for st in steps[:WBLOCK]:
                    acc += st
                    cum.append(acc)
                if cum != continuous[:WBLOCK]:
                    reasons.append("steps!=continuous[:12]")
                if positions[:WBLOCK] and positions[:WBLOCK] != continuous[:WBLOCK]:
                    reasons.append("positions!=continuous[:12]")
                if any(st <= 0 for st in steps[:WBLOCK]):
                    reasons.append("nonpositive step")
            if target not in books:
                reasons.append("target absent")
            else:
                ends, ids = books[target]
                # base/size consistency with declared paragraph when checkable
                exp_base = 0 if paragraph <= 1 else (ends[paragraph - 2] if paragraph - 2 < len(ends) else -1)
                if exp_base != -1 and exp_base != base:
                    reasons.append("base mismatch")
                if paragraph - 1 < len(ends):
                    exp_size = ends[paragraph - 1] - base
                    if exp_size != size:
                        reasons.append("size mismatch")
                if continuous[:WBLOCK] and base + continuous[WBLOCK - 1] - 1 >= len(ids):
                    reasons.append("12th position out of record")
            rec = {
                "id": sid, "target": target, "paragraph": paragraph, "base": base,
                "size": size, "lang": row.get("lang", ""), "source": source,
                "family": row.get("family", ""), "start": start,
                "positions": positions, "steps": steps[:WBLOCK],
                "continuous": continuous,
                "maximal_first": sum(1 for off in continuous if off <= size),
            }
            if reasons:
                invalid.append({"id": sid, "reasons": reasons})
            else:
                sites.append(rec)
    return sites, invalid


def codes_at_offsets(books, codes_of, target, base, offsets):
    ids = books[target][1]
    out = []
    for off in offsets:
        idx = base + off - 1
        out.append(codes_of(ids[idx]) if 0 <= idx < len(ids) else (0, 0, 0))
    return out


# --------------------------------------------------------------------------
# control position lists
# --------------------------------------------------------------------------
def steps_perm_positions(steps, perm):
    acc = 0; out = []
    for k in range(WBLOCK):
        acc += steps[perm[k]]
        out.append(acc)
    return out


def fixed_order(steps, perm):
    fixed_slots = set([0])
    for k in range(WBLOCK):
        if steps[k] == 1:
            fixed_slots.add(k)
    remaining_idx = [i for i in perm if i not in fixed_slots]
    order = [0] * WBLOCK
    it = iter(remaining_idx)
    for k in range(WBLOCK):
        order[k] = k if k in fixed_slots else next(it)
    return order


def fixed_perm_positions(steps, perm):
    order = fixed_order(steps, perm)
    acc = 0; out = []
    for k in range(WBLOCK):
        acc += steps[order[k]]
        out.append(acc)
    return out


# --------------------------------------------------------------------------
# words-control precomputed band matrices
# --------------------------------------------------------------------------
def build_A3(assoc, codes):
    A3 = [[[0] * WBLOCK for _ in range(WBLOCK)] for _ in range(BANDS)]
    for band in range(BANDS):
        Ab = A3[band]
        for x in range(WBLOCK):
            cx = codes[x]
            for y in range(WBLOCK):
                if x == y:
                    continue
                Ab[x][y] = _pair_value(assoc, band, cx, codes[y][1])
    return A3


def score_words_perm(A3, perm):
    a = [[0] * WBLOCK for _ in range(WBLOCK)]
    for (p, q, band) in PAIRS:
        a[p][q] = A3[band][perm[p]][perm[q]]
    return combine12(a)


# --------------------------------------------------------------------------
# controls: 999 trials x 3 methods; per-trial maxima (global + noticed subsets)
# --------------------------------------------------------------------------
def run_controls(assoc, books, codes_of, sites, leader):
    # precompute per-site data, bound to locals to keep the hot loop tight
    n = len(sites)
    site_A3 = [None] * n
    site_tgt = [None] * n
    site_base = [0] * n
    site_steps = [None] * n
    site_ids = [None] * n
    noticed_idx = [[], []]
    site_noticed = [[] for _ in range(n)]   # per-site list of noticed-arm indices
    for i, s in enumerate(sites):
        c = codes_at_offsets(books, codes_of, s["target"], s["base"],
                             s["continuous"][:WBLOCK])
        site_A3[i] = build_A3(assoc, c)
        site_tgt[i] = s["target"]
        site_base[i] = s["base"]
        site_steps[i] = s["steps"]
        site_ids[i] = books[s["target"]][1]
        for ni, (src, st) in enumerate(NOTICED):
            if s["source"] == src and s["start"] == st:
                noticed_idx[ni].append(i)
                site_noticed[i].append(ni)

    results = {}
    for method in ("steps", "fixed", "words"):
        ge_global = 0
        ge_noticed = [0, 0]
        maxima = []
        witnesses = []
        for j in range(1, TRIALS + 1):
            perm = perm_for(method, j)
            mx = NEG
            mx_noticed = [NEG, NEG]
            for i in range(n):
                if method == "words":
                    sc = score_words_perm(site_A3[i], perm)
                else:
                    steps_i = site_steps[i]
                    if method == "steps":
                        pos = steps_perm_positions(steps_i, perm)
                    else:
                        pos = fixed_perm_positions(steps_i, perm)
                    ids = site_ids[i]; b = site_base[i]; lids = len(ids)
                    c = [codes_of(ids[b + off - 1]) if 0 <= b + off - 1 < lids
                         else (0, 0, 0) for off in pos]
                    sc = score_codes(assoc, c)
                if sc > mx:
                    mx = sc
                    winner = i
                for ni in site_noticed[i]:
                    if sc > mx_noticed[ni]:
                        mx_noticed[ni] = sc
            # Reconstruct the maximizer with an independent implementation.
            item = sites[winner]
            ps = item['continuous'][:12]
            if method == 'words':
                ps = [ps[x] for x in perm]
            else:
                steps = item['steps']
                order = list(perm)
                if method == 'fixed':
                    fixed = {0}|{k for k,v in enumerate(steps) if v==1}
                    free = iter([k for k in order if k not in fixed])
                    order = [k if k in fixed else next(free) for k in range(12)]
                ps = [sum(steps[k] for k in order[:j+1]) for j in range(12)]
            check(all(1<=p<=item["size"] for p in ps), 'outside paragraph')
            c = codes_at_offsets(books, codes_of, item['target'], item['base'], ps)
            check(reference(assoc,c)==mx, "maximizer mismatch")
            maxima.append(mx)
            witnesses.append([j,item["id"],mx])
            if j==1 or j%100==0:
                print(method,j,flush=True)
            if mx >= leader["score"]:
                ge_global += 1
            for ni in range(2):
                if noticed_idx[ni] and leader["noticed"][ni] is not None \
                        and mx_noticed[ni] >= leader["noticed"][ni]["score"]:
                    ge_noticed[ni] += 1
        mm = sorted(maxima)
        results[method] = {
            "ge_global": ge_global,
            "trial_site_maximum": witnesses,
            "rank_global": (1 + ge_global) / (TRIALS + 1),
            "max_dist": {
                "min": mm[0], "p50": mm[len(mm) // 2], "p99": mm[int(0.99 * len(mm))],
                "max": mm[-1], "mean": sum(mm) / len(mm),
            },
            "ge_noticed": ge_noticed,
            "rank_noticed": [(1 + g) / (TRIALS + 1) if noticed_idx[ni] else None
                             for ni, g in enumerate(ge_noticed)],
        }
    worst = max(results[m]["rank_global"] for m in results)
    return results, worst, noticed_idx


# --------------------------------------------------------------------------
# shortlist + uncertainty (frozen before any reading)
# --------------------------------------------------------------------------
def freeze_shortlist(actual, limit=12):
    ordered = sorted(actual, key=lambda r: (-r["score"], r["target"], r["paragraph"],
                                            r["source"], r["start"]))
    used_fam = set()
    picked = []
    for r in ordered:
        srcfam = r["family"] or r["source"]
        dstfam = r["target"]
        if srcfam in used_fam or dstfam in used_fam:
            continue
        used_fam.add(srcfam); used_fam.add(dstfam)
        picked.append(r)
        if len(picked) >= limit:
            break
    return picked


def bootstrap_rank_interval(scores_actual, leader_score, iters=1000, seed=7):
    """Report the leader's within-field rank stability under resampling of the
    actual field (a transparent uncertainty statement, not a p-value)."""
    rng = random.Random(seed)
    n = len(scores_actual)
    if n == 0:
        return None
    ranks = []
    arr = scores_actual
    for _ in range(iters):
        sample = [arr[rng.randrange(n)] for _ in range(n)]
        ge = sum(1 for v in sample if v >= leader_score)
        ranks.append(ge / n)
    ranks.sort()
    return {"lo": ranks[int(0.025 * iters)], "hi": ranks[int(0.975 * iters)],
            "median": ranks[iters // 2]}


# --------------------------------------------------------------------------
# written forms for cards (loaded lazily for needed paragraphs only)
# --------------------------------------------------------------------------
def load_forms_for(raw, needed):
    """needed: set of (pin, paragraph). Returns {(pin,par): [written tokens]}."""
    forms = {}
    if not needed:
        return forms
    with open(os.path.join(raw, "forms.tsv"), encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            key = (parts[0], int(parts[1]))
            if key in needed:
                forms[key] = parts[2:]
    return forms


def words_at_para(forms, pin, paragraph, offsets):
    toks = forms.get((pin, paragraph))
    if toks is None:
        return None
    out = []
    for off in offsets:
        out.append(toks[off - 1] if 1 <= off <= len(toks) else "")
    return out


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def main(raw, out):
    os.makedirs(out, exist_ok=False)

    meta = load_records_csv(raw)
    code1, code2, maxid = load_forms_index(raw)
    codes_of = make_coder(code1, code2)
    books, total_tokens, splits = load_records_tsv(raw)

    # ---- train on AB, split != 0
    ab_train = {pin: v for pin, v in books.items()
                if pin[:2] == "AB" and splits.get(pin, -1) not in (-1, 0)}
    obs, population, nblocks = train(ab_train, code1, code2)
    assoc, kept = finalize_assoc(obs, population)
    del obs, population
    model_fp = hashlib.sha256(
        ("%s|%d|%d|%d|%s" % (VERSION, nblocks, kept, len(assoc), repr(VIEW_W)))
        .encode()).hexdigest()[:16]

    # ---- held-out sensitivity on AB split 0
    held = heldout_sensitivity(assoc, books, splits, codes_of)

    # ---- sites
    sites, invalid = load_sites(raw, books, meta)
    # score the actual first-12 of each site
    for s in sites:
        c = codes_at_offsets(books, codes_of, s["target"], s["base"],
                             s["continuous"][:WBLOCK])
        s["score"] = score_codes(assoc, c)
    # The candidate field is the 9,257 paths with room for six words after twelve
    # (continuous length >= 18). Only these can carry the required continuation;
    # the controls permute these same sites, preserving source opportunity.
    field = [s for s in sites if len(s["continuous"]) >= 18]
    check(len(sites)==14723 and len(field)==9257 and not invalid, "site inventory mismatch")
    print("coverage", len(field), "AB blocks", nblocks, "held-out", held, flush=True)
    field_scores = [s["score"] for s in field]

    if not field:
        leader = {"score": NEG, "noticed": [None, None]}
    else:
        best = max(field, key=lambda r: (r["score"], ))
        # leaders restricted to the two noticed starts
        noticed_leaders = []
        for (src, st) in NOTICED:
            sub = [r for r in field if r["source"] == src and r["start"] == st]
            noticed_leaders.append(max(sub, key=lambda r: r["score"]) if sub else None)
        leader = {
            "score": best["score"], "id": best["id"],
            "target": best["target"], "source": best["source"],
            "noticed": [({"id": nl["id"], "score": nl["score"]} if nl else None)
                        for nl in noticed_leaders],
        }

    # ---- controls (999 x 3) over the candidate field
    if field:
        control_results, worst_rank, noticed_idx = run_controls(
            assoc, books, codes_of, field, leader)
    else:
        control_results, worst_rank, noticed_idx = {}, None, [[], []]

    # ---- freeze shortlist + uncertainty (BEFORE reading)
    shortlist = freeze_shortlist(field, limit=12)
    boot = bootstrap_rank_interval(field_scores, leader["score"]) if field else None

    # long panel: distinct maximal first-paragraph results of >= 14 words
    long_rows = [s for s in sites if s["maximal_first"] >= 14]
    seen = set(); long_panel = []
    for s in sorted(long_rows, key=lambda r: (-r["maximal_first"], -r["score"], r["id"])):
        n = s["maximal_first"]
        key_words = tuple(s["continuous"][:n])
        sig = (s["target"], s["paragraph"], key_words)
        if sig in seen:
            continue
        seen.add(sig)
        long_panel.append(s)

    # ---- optional external comparisons (recorded skipped if files absent)
    external = {}
    for fn, label in (("whole.py", "reserved_excerpts"),):
        external[label] = ("present (not auto-executed; no subprocess policy)"
                           if os.path.exists(os.path.join(raw, fn)) else "absent: skipped")

    # ---- build blind packet for the shortlist panel ----------------------
    # arms per frozen site: candidate, fixed@1, words@1, intact.
    needed = set()
    for s in shortlist:
        needed.add((s["target"], s["paragraph"]))
    for s in long_panel:
        needed.add((s["target"], s["paragraph"]))
    forms = load_forms_for(raw, needed)

    perm_fixed1 = perm_for("fixed", 1)
    perm_words1 = perm_for("words", 1)

    cards = []          # public: number -> words only
    keyrows = []        # private: number -> identity
    coord_rows = []     # numbers only
    withheld = []       # separate continuation (closed)

    def add_card(arm, site, offsets_para):
        words = words_at_para(forms, site["target"], site["paragraph"], offsets_para)
        cards.append({"arm": arm, "site": site["id"], "words": words, "positions": offsets_para})

    for s in shortlist:
        base, size = s["base"], s["size"]
        cont12 = s["continuous"][:WBLOCK]           # == paragraph offsets here
        # candidate
        add_card("candidate", s, cont12)
        # words@1 : same words reordered
        add_card("words", s, [cont12[perm_words1[k]] for k in range(WBLOCK)])
        # fixed@1 : reselect positions in-paragraph
        fpos = fixed_perm_positions(s["steps"], perm_fixed1)
        add_card("fixed", s, fpos)
        # intact passage in same destination paragraph
        span = max(size - (WBLOCK - 1), 1)
        off0 = _hint("new-plain-v1/%s/%d" % (s["target"], s["paragraph"])) % span
        add_card("intact", s, [off0 + 1 + k for k in range(WBLOCK)])
        # withheld continuation (positions 13..18) -- never carded, kept closed;
        # only offsets are stored so the six words stay unopened until post-blind.
        cont_tail = s["continuous"][WBLOCK:WBLOCK + 6]
        withheld.append({"site": s["id"], "continuation_offsets": cont_tail})

    short_count = len(cards)
    # long panel cards: kept / mixed / plain
    for s in long_panel:
        n = s["maximal_first"]
        cont = s["continuous"][:n]
        add_card_long(cards, forms, s, "kept", cont)
        mix_perm = sorted(range(n), key=lambda i: _h("long-words-v1/%d/%d" % (n, i)))
        add_card_long(cards, forms, s, "mixed", [cont[mix_perm[i]] for i in range(n)])
        starts = max(s["size"] - (n - 1), 1)
        po = _hint("long-plain-v1/%s/%d" % (s["target"], s["paragraph"])) % starts
        add_card_long(cards, forms, s, "plain", [po + 1 + k for k in range(n)])

    # The much longer panel stays isolated from all first-twelve readings.
    hidden_long = cards[short_count:]
    cards = cards[:short_count]
    def label_hash(c):
        return _h("blind-order-v1/%s/%d" % (c["arm"], c["site"]))
    for sub in (cards,hidden_long):
        sub.sort(key=label_hash)
        for num,c in enumerate(sub,1):
            c["number"] = num
            check(all(c["words"]), "absent printed form")
    for c in cards:
        keyrows.append({"number": c["number"], "arm": c["arm"], "site": c["site"]})
    with open(os.path.join(out, "long_panel_cards.json"),"w",encoding="utf-8") as f:
        json.dump(hidden_long,f,ensure_ascii=False)
    # ---- self-check: independent recompute on a sample -------------------
    selfcheck = independent_recompute(assoc, books, codes_of, sites[:50]+shortlist)
    check(not selfcheck["mismatches"],"reference mismatch")

    # ---- write deliverables ---------------------------------------------
    summary = {
        "version": VERSION,
        "model_fingerprint": model_fp,
        "config": {
            "window": WBLOCK, "trials": TRIALS, "alpha": ALPHA,
            "mincount": MINCOUNT, "zclamp": ZCLAMP, "view_weights": VIEW_W,
            "bands": "d=1 | d in 2..3 | d in 4..11",
            "scored_unit": "first 12 of continuous; last 6 withheld & unscored",
        },
        "corpus": {
            "records": len(meta), "tokens": total_tokens,
            "ab_train_records": len(ab_train), "train_blocks": nblocks,
            "assoc_entries": len(assoc),
        },
        "heldout_sensitivity": held,
        "sites": {
            "loaded": len(sites), "invalid": len(invalid),
            "candidate_field_with_six_after": len(field),
            "long_results_ge14": len(long_panel),
        },
        "invalid_examples": invalid[:20],
        "actual_leader": {k: leader[k] for k in leader if k != "noticed"} if field else None,
        "actual_leader_noticed": leader["noticed"] if field else None,
        "score_distribution": score_summary(field_scores),
        "controls": control_results,
        "worst_rank_global": worst_rank,
        "numerical_lead": (worst_rank is not None and worst_rank <= 0.01),
        "uncertainty_bootstrap_rank": boot,
        "shortlist": [
            {"rank": i + 1, "id": s["id"], "target": s["target"],
             "paragraph": s["paragraph"], "source": s["source"],
             "start": s["start"], "score": s["score"]}
            for i, s in enumerate(shortlist)
        ],
        "external_comparisons": external,
        "blind_packet": {"cards": len(cards), "arms": sorted(set(c["arm"] for c in cards))},
        "selfcheck": selfcheck,
        "notes": [
            "All English glosses are deferred to blind reading; none produced here.",
            "Exclusions are taken exactly as present in sites.csv.gz.",
            "No candidate is held to a known phrase; scoring is identical across arms.",
        ],
    }
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    # cards.json: public, numbered, original-script only (no sources/scores)
    public_cards = [{"number": c["number"], "words": c["words"]} for c in cards]
    with open(os.path.join(out, "cards.json"), "w", encoding="utf-8") as f:
        json.dump(public_cards, f, ensure_ascii=False, indent=2)

    # key.json: private de-anonymization
    with open(os.path.join(out, "key.json"), "w", encoding="utf-8") as f:
        json.dump({"version": VERSION, "map": keyrows}, f, ensure_ascii=False, indent=2)

    # coordinates.csv: numbers only (no text)
    with open(os.path.join(out, "coordinates.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["number", "arm", "site", "target", "paragraph", "base",
                    "size", "source", "start", "card_positions", "continuous18"])
        by_site = {s["id"]: s for s in sites}
        for c in cards:
            s = by_site.get(c["site"])
            if s is None:
                continue
            w.writerow([c["number"], c["arm"], s["id"], s["target"], s["paragraph"],
                        s["base"], s["size"], s["source"], s["start"],
                        " ".join(map(str, c["positions"])),
                        " ".join(map(str, s["continuous"][:18]))])

    # withheld.json: separate continuation (offsets only; closed until post-blind)
    with open(os.path.join(out, "withheld.json"), "w", encoding="utf-8") as f:
        json.dump({"version": VERSION,
                   "note": "continuation positions 13-18; opened only after blind reading",
                   "entries": withheld}, f, ensure_ascii=False, indent=2)

    # long panel coordinates (numbers only)
    with open(os.path.join(out, "long_panel_coordinates.csv"), "w",
              encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["site", "target", "paragraph", "base", "size",
                    "maximal_first", "source", "start", "continuous"])
        for s in long_panel:
            w.writerow([s["id"], s["target"], s["paragraph"], s["base"], s["size"],
                        s["maximal_first"], s["source"], s["start"],
                        " ".join(map(str, s["continuous"]))])

    return 0


def add_card_long(cards, forms, site, arm, offsets_para):
    words = words_at_para(forms, site["target"], site["paragraph"], offsets_para)
    cards.append({"arm": arm, "site": site["id"], "words": words})


def score_summary(scores):
    if not scores:
        return None
    ss = sorted(scores)
    n = len(ss)
    return {"n": n, "min": ss[0], "p50": ss[n // 2],
            "p90": ss[int(0.90 * n)], "p99": ss[min(n - 1, int(0.99 * n))],
            "max": ss[-1], "mean": sum(ss) / n}


def reference(assoc,codes):
    """Independent slow calculation of bands, views, halves and integration."""
    before=[[] for _ in codes]
    after=[[] for _ in codes]
    for j,(_,head,_) in enumerate(codes):
        for i,(fid,h,t) in enumerate(codes[:j]):
            band = 0 if j-i==1 else (1 if j-i<4 else 2)
            score = 0
            for view,(a,w) in enumerate(((t,2),(h,1),(fid,2))):
                key = ((band*3+view)*(MASK+1)+a)*(MASK+1)+head
                score += w * assoc.get(key,0)
            before[j].append(score)
            after[i].append(score)
    def strength(seq):
        top=sorted(seq,reverse=True)
        return top[0]+(top[1]//2 if len(top)>1 else 0)
    integ=[min(strength(s) for s in (x,y) if s) for x,y in zip(before,after)]
    return sum(sorted(integ)[:-2])+min(sum(integ[i:i+3]) for i in range(10))


def independent_recompute(assoc, books, codes_of, sample):
    """A second, deliberately naive implementation of the measure, used only to
    verify the fast path. Returns the number checked and any mismatch."""
    def naive(codes):
        return reference(assoc,codes)
    checked = 0
    mism = []
    wperm = perm_for("words", 1)
    for s in sample:
        c = codes_at_offsets(books, codes_of, s["target"], s["base"],
                             s["continuous"][:WBLOCK])
        fast = score_codes(assoc, c)
        slow = naive(c)
        checked += 1
        if fast != slow:
            mism.append({"id": s["id"], "kind": "scorer", "fast": fast, "slow": slow})
        # verify the words-control fast path (A3 matrix) matches the canonical
        # scorer applied to the permuted word sequence
        A3 = build_A3(assoc, c)
        wfast = score_words_perm(A3, wperm)
        wslow = score_codes(assoc, [c[wperm[k]] for k in range(WBLOCK)])
        if wfast != wslow:
            mism.append({"id": s["id"], "kind": "words-path",
                         "fast": wfast, "slow": wslow})
    return {"checked": checked, "mismatches": mism}


if __name__ == "__main__":
    check(len(sys.argv) == 3, "usage: python3 -B study.py RAW OUT")
    sys.exit(main(sys.argv[1], sys.argv[2]))
