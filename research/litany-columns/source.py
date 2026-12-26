#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Does the variable word of a litany read down the column?

Pre-registered instrument for source.md. Offline, Python 3.9 standard library
only; no network, no subprocess, no imports from outside this study. The script
has NOT been executed; it produces candidates and placebos, scores them by
attested adjacency, and writes masked reading packets. It states no findings.

Call:  python3 -B source.py RAW OUT

RAW must contain:
  records.csv     header pin,family,panel,lang,split,words,paragraphs,unknown
  records.tsv     space delimited, no header:
                    pin family lang split n ending1..endingN totalTokens id1..idT
  forms.tsv       UTF-8, no header: pin TAB para TAB word TAB word ...
  forms-index.tsv no header: integer_id TAB abjad_value TAB normalized_word

Everything written goes under OUT. If OUT already holds our results the script
exits without changing anything.
"""

import csv
import hashlib
import json
import os
import random
import sys
from collections import Counter, defaultdict

# ----------------------------------------------------------------------------
# Frozen parameters (mirror source.md). Changing any of these makes a new study.
# ----------------------------------------------------------------------------
MIN_PARAS = 6          # a litany candidate needs at least this many paragraphs
COVERAGE = 0.70        # the refrain must open at least this share of paragraphs
MIN_SPINE = 6          # at least this many words after the refrain
FREQ_CAP = 0.001       # a "content" word has corpus frequency at most this share
PERMS = 1000           # seeded order-shuffles per stream for the null
SEED = 20241224
BINOM_ALPHA = 0.05     # per-text order-null threshold
BINOM_DECISION = 0.01  # one-sided binomial threshold on k successes
MIN_CANDIDATES = 20    # fewer than this on the development set => NO_DATA
RESERVED_SPLIT = "4"   # held out for confirmation
FAM_CAP = 16           # cap on families stored per pair (beyond: treat as widespread)
MAX_DISTINCT = 220     # skip the order-null if a stream has more distinct tokens
N_PLANTS = 20          # planted genuine runs for the sensitivity check
PLANT_LEN = 6          # length of each planted run

SLOTS = ("after_refrain", "first", "last", "middle", "before_refrain")
PRIMARY_SLOT = "after_refrain"


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def die(msg):
    sys.stderr.write(msg + "\n")
    sys.exit(1)


def sha256_file(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    except OSError:
        return None
    return h.hexdigest()


def grow_refrain(paras, total, coverage):
    """Longest opening token-id run shared by >= coverage of paragraphs.

    paras: list of lists of ints. Returns the refrain as a list of ints
    (possibly empty)."""
    refrain = []
    matching = list(range(len(paras)))  # paragraph indices still matching
    need = coverage * total
    while True:
        counts = Counter()
        pos = len(refrain)
        for i in matching:
            if len(paras[i]) > pos:
                counts[paras[i][pos]] += 1
        if not counts:
            break
        tok, c = counts.most_common(1)[0]
        if c < need:
            break
        refrain.append(tok)
        matching = [i for i in matching if len(paras[i]) > pos and paras[i][pos] == tok]
    return refrain


def grow_suffix(paras, total, coverage):
    """Same as grow_refrain but on reversed paragraphs; returns the closing
    run in reading order (list of ints) or []."""
    rev = [p[::-1] for p in paras]
    r = grow_refrain(rev, total, coverage)
    return r[::-1]


def qualifying_indices(paras, refrain):
    pos = len(refrain)
    out = []
    for i, p in enumerate(paras):
        if len(p) > pos and p[:pos] == refrain:
            out.append(i)
    return out


def build_slots(paras, qual, refrain, suffix):
    """Return {slot: [(para_index, offset), ...]} over the qualifying paragraphs.
    offset is a 0-based index into the paragraph's token list."""
    rpos = len(refrain)
    slots = {s: [] for s in SLOTS}
    for i in qual:
        p = paras[i]
        n = len(p)
        slots["after_refrain"].append((i, rpos))
        slots["first"].append((i, 0))
        slots["last"].append((i, n - 1))
        slots["middle"].append((i, n // 2))
        if suffix:
            bpos = n - len(suffix) - 1
            if bpos > rpos:  # a real word, not inside either refrain
                slots["before_refrain"].append((i, bpos))
    if len(slots["before_refrain"]) < MIN_SPINE:
        slots.pop("before_refrain")
    return slots


# ----------------------------------------------------------------------------
# Input parsing
# ----------------------------------------------------------------------------
def load_records_csv(path):
    """pin -> dict(panel, lang, split, paragraphs, unknown)."""
    meta = {}
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            pin = (row.get("pin") or "").strip()
            if not pin:
                continue
            meta[pin] = {
                "family": (row.get("family") or "").strip(),
                "panel": (row.get("panel") or "").strip(),
                "lang": (row.get("lang") or "").strip(),
                "split": (row.get("split") or "").strip(),
            }
    return meta


def load_forms_index(path):
    """id(int) -> (abjad str, normalized str)."""
    idx = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            try:
                wid = int(parts[0])
            except ValueError:
                continue
            idx[wid] = (parts[1], parts[2])
    return idx


def iter_records_tsv(path):
    """Yield (pin, family, lang, split, paras) where paras is a list of lists
    of token ids. Malformed lines are skipped and counted by the caller via the
    second yielded value being None."""
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            t = line.split()
            if len(t) < 6:
                yield (None, None, None, None, None)
                continue
            pin, family, lang, split = t[0], t[1], t[2], t[3]
            try:
                n = int(t[4])
            except ValueError:
                yield (None, None, None, None, None)
                continue
            if n < 1 or len(t) < 5 + n + 1:
                yield (None, None, None, None, None)
                continue
            try:
                ends = [int(x) for x in t[5:5 + n]]
                total = int(t[5 + n])
            except ValueError:
                yield (None, None, None, None, None)
                continue
            id_start = 5 + n + 1
            ids_raw = t[id_start:]
            if len(ids_raw) != total or (ends and ends[-1] != total):
                yield (None, None, None, None, None)
                continue
            try:
                ids = [int(x) for x in ids_raw]
            except ValueError:
                yield (None, None, None, None, None)
                continue
            paras = []
            prev = 0
            ok = True
            for e in ends:
                if e < prev or e > total:
                    ok = False
                    break
                paras.append(ids[prev:e])
                prev = e
            if not ok:
                yield (None, None, None, None, None)
                continue
            yield (pin, family, lang, split, paras)


def load_forms(path, needed_pins):
    """pin -> {para_number(1-based): [written tokens]} for needed pins only."""
    out = defaultdict(dict)
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            pin = parts[0]
            if pin not in needed_pins:
                continue
            try:
                para = int(parts[1])
            except ValueError:
                continue
            words = parts[2:]
            if not words:
                continue
            out[pin][para] = words
    return out


# ----------------------------------------------------------------------------
# Scoring
# ----------------------------------------------------------------------------
def content_set_pairs(stream_ids, is_content):
    """All ordered content pairs (a,b), a!=b, drawn from a stream's tokens."""
    toks = [w for w in stream_ids if is_content(w)]
    uniq = sorted(set(toks))
    pairs = set()
    for a in uniq:
        for b in uniq:
            if a != b:
                pairs.add((a, b))
    return pairs


def att_statistic(stream_ids, is_content, attested):
    """Number of consecutive content pairs that are attested. `attested` is a
    callable (a,b)->bool."""
    c = 0
    for i in range(len(stream_ids) - 1):
        a, b = stream_ids[i], stream_ids[i + 1]
        if a != b and is_content(a) and is_content(b) and attested(a, b):
            c += 1
    return c


def eligible_pairs(stream_ids, is_content):
    c = 0
    for i in range(len(stream_ids) - 1):
        a, b = stream_ids[i], stream_ids[i + 1]
        if a != b and is_content(a) and is_content(b):
            c += 1
    return c


def order_null(stream_ids, is_content, attested, rng):
    """Return (observed, pvalue) for the order placebo, or (observed, None) if
    the stream is too wide to permute."""
    observed = att_statistic(stream_ids, is_content, attested)
    distinct = len(set(stream_ids))
    if distinct > MAX_DISTINCT:
        return observed, None
    work = list(stream_ids)
    ge = 0
    for _ in range(PERMS):
        rng.shuffle(work)
        if att_statistic(work, is_content, attested) >= observed:
            ge += 1
    return observed, (1 + ge) / (PERMS + 1)


def binom_sf_at_least(k, n, p):
    """P(X >= k) for X ~ Binomial(n, p), exact, standard library only."""
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    # comb is available in math from 3.8
    from math import comb
    total = 0.0
    q = 1.0 - p
    for j in range(k, n + 1):
        total += comb(n, j) * (p ** j) * (q ** (n - j))
    return total


# ----------------------------------------------------------------------------
# Built-in self tests (independent of RAW)
# ----------------------------------------------------------------------------
def self_tests():
    notes = []

    # Refrain growth and slotting on a synthetic litany.
    # refrain = [9, 9] ("ya man"), variable word after it differs per line.
    paras = [
        [9, 9, 100, 7],
        [9, 9, 101, 7],
        [9, 9, 102, 7],
        [9, 9, 103, 7],
        [9, 9, 104, 7],
        [9, 9, 105, 7],
        [5, 5, 5],          # non-matching line (below coverage, excluded)
    ]
    total = len(paras)
    refrain = grow_refrain(paras, total, 0.70)
    if refrain != [9, 9]:
        notes.append("refrain_growth")
    qual = qualifying_indices(paras, refrain)
    if qual != [0, 1, 2, 3, 4, 5]:
        notes.append("qualifying")
    suffix = grow_suffix(paras, total, 0.70)
    if suffix != [7]:
        notes.append("suffix_growth")
    slots = build_slots(paras, qual, refrain, suffix)
    spine_ids = [paras[i][o] for (i, o) in slots["after_refrain"]]
    if spine_ids != [100, 101, 102, 103, 104, 105]:
        notes.append("spine_selection")
    if "before_refrain" in slots:
        notes.append("before_refrain_should_be_dropped")  # only 1 word before 7

    # Attestation statistic and the order null.
    content = {100, 101, 102, 103, 104, 105}
    is_content = lambda w: w in content
    # Pretend only the adjacent pair (100,101) is attested.
    attested = lambda a, b: (a, b) == (100, 101)
    seq = [100, 101, 102, 103, 104, 105]
    if att_statistic(seq, is_content, attested) != 1:
        notes.append("att_statistic")
    if eligible_pairs(seq, is_content) != 5:
        notes.append("eligible_pairs")
    rng = random.Random(1)
    obs, p = order_null(seq, is_content, attested, rng)
    if obs != 1 or p is None or not (0.0 < p <= 1.0):
        notes.append("order_null")

    # Planting mechanics: a fully attested run must beat its scramble.
    allpairs = {(100, 101), (101, 102), (102, 103), (103, 104), (104, 105)}
    att2 = lambda a, b: (a, b) in allpairs
    real = [100, 101, 102, 103, 104, 105]
    scr = [102, 100, 105, 101, 104, 103]
    if not att_statistic(real, is_content, att2) > att_statistic(scr, is_content, att2):
        notes.append("planting_separation")

    # Binomial tail sanity.
    if not (binom_sf_at_least(1, 10, 0.05) < 0.5):
        notes.append("binom")

    return notes


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    if len(sys.argv) != 3:
        die("usage: python3 -B source.py RAW OUT")
    raw = sys.argv[1]
    out = sys.argv[2]

    p_records_csv = os.path.join(raw, "records.csv")
    p_records_tsv = os.path.join(raw, "records.tsv")
    p_forms = os.path.join(raw, "forms.tsv")
    p_index = os.path.join(raw, "forms-index.tsv")

    # Self tests first; they do not need RAW.
    st = self_tests()

    summary = {
        "study": "litany-spine-attested-adjacency",
        "outcome": None,
        "self_check": {"synthetic_failures": st, "ok": (len(st) == 0)},
        "settings": {
            "MIN_PARAS": MIN_PARAS, "COVERAGE": COVERAGE, "MIN_SPINE": MIN_SPINE,
            "FREQ_CAP": FREQ_CAP, "PERMS": PERMS, "SEED": SEED,
            "BINOM_ALPHA": BINOM_ALPHA, "BINOM_DECISION": BINOM_DECISION,
            "MIN_CANDIDATES": MIN_CANDIDATES, "RESERVED_SPLIT": RESERVED_SPLIT,
            "FAM_CAP": FAM_CAP, "MAX_DISTINCT": MAX_DISTINCT,
            "slots": list(SLOTS), "primary_slot": PRIMARY_SLOT,
        },
    }

    # Refuse to overwrite existing results.
    existing = []
    for name in ("summary.json", "candidates.tsv", "key.tsv", "planted.tsv"):
        if os.path.exists(os.path.join(out, name)):
            existing.append(name)
    if os.path.isdir(os.path.join(out, "packets")):
        existing.append("packets/")
    if existing:
        die("OUT already holds results (%s); not overwriting." % ", ".join(existing))

    for p in (p_records_csv, p_records_tsv, p_forms, p_index):
        if not os.path.exists(p):
            summary["outcome"] = "missing_input"
            summary["missing"] = p
            os.makedirs(out, exist_ok=True)
            with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as f:
                json.dump(summary, f, ensure_ascii=False, indent=2)
            die("missing input: %s" % p)

    if st:
        summary["outcome"] = "self_check_failed"
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        die("self check failed: %s" % ", ".join(st))

    summary["input_digests"] = {
        "records.csv": sha256_file(p_records_csv),
        "records.tsv": sha256_file(p_records_tsv),
        "forms.tsv": sha256_file(p_forms),
        "forms-index.tsv": sha256_file(p_index),
    }

    meta = load_records_csv(p_records_csv)
    index = load_forms_index(p_index)

    # ------------------------------------------------------------------ Pass A
    # Detect candidates, build slot streams, accumulate unigram counts, and
    # start the planting pool. Keep only compact per-candidate records.
    unigram = Counter()
    total_tokens = 0
    n_records = 0
    n_malformed = 0
    candidates = []        # list of dicts
    plant_pool = []        # list of planted id-runs (filled before cap)
    needed_pins = set()

    for (pin, family, lang, split, paras) in iter_records_tsv(p_records_tsv):
        if pin is None:
            n_malformed += 1
            continue
        n_records += 1
        for p in paras:
            unigram.update(p)
            total_tokens += len(p)

        # Planting: harvest a few genuine adjacent runs of length PLANT_LEN
        # from early records (filled before we know which are content, so we
        # keep the raw ids and decide content later).
        if len(plant_pool) < N_PLANTS:
            flat = [w for para in paras for w in para]
            if len(flat) >= PLANT_LEN:
                start = (hash(pin) % max(1, len(flat) - PLANT_LEN + 1))
                plant_pool.append((family, flat[start:start + PLANT_LEN]))

        if len(paras) < MIN_PARAS:
            continue
        total = len(paras)
        refrain = grow_refrain(paras, total, COVERAGE)
        if len(refrain) < 1:
            continue
        qual = qualifying_indices(paras, refrain)
        if len(qual) < MIN_SPINE:
            continue
        suffix = grow_suffix(paras, total, COVERAGE)
        slots = build_slots(paras, qual, refrain, suffix)

        info = meta.get(pin, {})
        cand = {
            "pin": pin,
            "family": family,
            "panel": info.get("panel", ""),
            "lang": lang,
            "split": split,
            "n_paras": total,
            "refrain_len": len(refrain),
            "slots": {},  # slot -> list of (para_index0, offset, token_id)
        }
        for s, picks in slots.items():
            cand["slots"][s] = [(i, o, paras[i][o]) for (i, o) in picks]
        candidates.append(cand)
        needed_pins.add(pin)

    cap_count = FREQ_CAP * total_tokens if total_tokens else 0.0
    content_ids = {w for w, c in unigram.items() if c <= cap_count}
    is_content = lambda w: w in content_ids

    summary["corpus"] = {
        "records": n_records,
        "malformed_records": n_malformed,
        "tokens": total_tokens,
        "types": len(unigram),
        "content_cap_count": cap_count,
        "content_types": len(content_ids),
        "candidates": len(candidates),
    }

    if not candidates:
        summary["outcome"] = "NO_DATA"
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        return

    # ------------------------------------------------- Build the query set
    # All ordered content pairs reachable within any candidate stream, plus the
    # planted runs (for the mechanics check, any-family attestation is allowed).
    query = set()
    for cand in candidates:
        toks = []
        for s, picks in cand["slots"].items():
            toks.extend(w for (_, _, w) in picks)
        query |= content_set_pairs(toks, is_content)

    plants = []
    for fam, run in plant_pool:
        crun = [w for w in run if is_content(w)]
        if len(crun) >= 3:
            rng = random.Random(SEED ^ (hash(fam) & 0xFFFFFFFF))
            scr = list(crun)
            rng.shuffle(scr)
            plants.append({"family": fam, "run": crun, "scramble": scr})
            for seq in (crun, scr):
                for i in range(len(seq) - 1):
                    if seq[i] != seq[i + 1]:
                        query.add((seq[i], seq[i + 1]))
                        query.add((seq[i + 1], seq[i]))

    # ------------------------------------------------------------------ Pass B
    # Count, for every query pair, the set of families in which it occurs
    # adjacent (bounded by FAM_CAP; beyond that the pair is "widespread").
    pair_fams = {}  # (a,b) -> set(family) OR True (widespread)
    for (pin, family, lang, split, paras) in iter_records_tsv(p_records_tsv):
        if pin is None:
            continue
        for para in paras:
            for i in range(len(para) - 1):
                key = (para[i], para[i + 1])
                if key in query:
                    cur = pair_fams.get(key)
                    if cur is True:
                        continue
                    if cur is None:
                        pair_fams[key] = {family}
                    elif family not in cur:
                        if len(cur) >= FAM_CAP:
                            pair_fams[key] = True
                        else:
                            cur.add(family)

    def attested_other_family(a, b, fam):
        """True if (a,b) adjacent in some family other than `fam`."""
        v = pair_fams.get((a, b))
        if v is True:
            return True
        if v is None:
            return False
        return any(f != fam for f in v)

    def attested_any(a, b):
        v = pair_fams.get((a, b))
        return v is True or (v is not None and len(v) > 0)

    # ------------------------------------------------- Score candidates & nulls
    rows = []  # for candidates.tsv
    streams_for_packet = []  # dicts with label/slot/picks for masking

    dev_k = {s: 0 for s in SLOTS}
    dev_n = {s: 0 for s in SLOTS}
    hold_k = 0
    hold_n = 0

    for ci, cand in enumerate(candidates):
        fam = cand["family"]
        att = lambda a, b, _f=fam: attested_other_family(a, b, _f)
        row = {
            "pin": cand["pin"], "family": fam, "panel": cand["panel"],
            "lang": cand["lang"], "split": cand["split"],
            "n_paras": cand["n_paras"], "refrain_len": cand["refrain_len"],
            "slot": {},
        }
        for s in SLOTS:
            picks = cand["slots"].get(s)
            if not picks or len(picks) < MIN_SPINE:
                continue
            ids = [w for (_, _, w) in picks]
            rng = random.Random((SEED ^ (ci * 1000003) ^ hash(s)) & 0x7FFFFFFF)
            obs, pval = order_null(ids, is_content, att, rng)
            row["slot"][s] = {
                "spine_len": len(ids),
                "eligible": eligible_pairs(ids, is_content),
                "attested": obs,
                "null_p": pval,
            }
            is_dev = cand["split"] != RESERVED_SPLIT
            if pval is not None:
                if is_dev:
                    dev_n[s] += 1
                    if pval <= BINOM_ALPHA:
                        dev_k[s] += 1
                if s == PRIMARY_SLOT and not is_dev:
                    hold_n += 1
                    if pval <= BINOM_ALPHA:
                        hold_k += 1
            # Queue streams for the masked packet. Every available slot gives
            # one full stream; the primary slot also gives its two halves, so a
            # reader can judge continuation after unmasking. Labels are opaque
            # in the packet; the mapping lives only in key.tsv.
            streams_for_packet.append({
                "label": "C%05d_%s" % (ci, s),
                "slot": s, "cand": cand, "picks": picks, "half": "full",
            })
            if s == PRIMARY_SLOT:
                half = len(picks) // 2
                streams_for_packet.append({
                    "label": "C%05d_%s_h1" % (ci, s),
                    "slot": s, "cand": cand, "picks": picks[:half], "half": "first",
                })
                streams_for_packet.append({
                    "label": "C%05d_%s_h2" % (ci, s),
                    "slot": s, "cand": cand, "picks": picks[half:], "half": "second",
                })
        rows.append(row)

    # ------------------------------------------------ Planting (mechanics only)
    planted_rows = []
    sep = 0
    for pl in plants:
        r_obs = att_statistic(pl["run"], is_content, lambda a, b: attested_any(a, b))
        s_obs = att_statistic(pl["scramble"], is_content, lambda a, b: attested_any(a, b))
        elig = eligible_pairs(pl["run"], is_content)
        planted_rows.append({
            "family": pl["family"], "len": len(pl["run"]),
            "eligible": elig, "run_attested": r_obs, "scramble_attested": s_obs,
        })
        if r_obs > s_obs:
            sep += 1
    plant_ok = (len(planted_rows) == 0) or (sep >= max(1, (3 * len(planted_rows)) // 4))
    summary["self_check"]["planting"] = {
        "cases": len(planted_rows), "separated": sep, "ok": plant_ok,
    }

    # ----------------------------------------------------------- Decision
    n_prim = dev_n[PRIMARY_SLOT]
    k_prim = dev_k[PRIMARY_SLOT]
    binom_p = binom_sf_at_least(k_prim, n_prim, BINOM_ALPHA) if n_prim else 1.0
    slot_max = all(
        k_prim > dev_k[s] for s in SLOTS if s != PRIMARY_SLOT and dev_n[s] > 0
    ) and n_prim > 0
    hold_binom_p = binom_sf_at_least(hold_k, hold_n, BINOM_ALPHA) if hold_n else 1.0

    if not plant_ok:
        outcome = "self_check_failed"
    elif n_prim < MIN_CANDIDATES:
        outcome = "NO_DATA"
    elif binom_p <= BINOM_DECISION and slot_max:
        outcome = "NEEDS_READING"
    else:
        outcome = "NOT_SHOWN"

    summary["outcome"] = outcome
    summary["development"] = {
        "n_by_slot": dev_n, "k_by_slot": dev_k,
        "primary_n": n_prim, "primary_k": k_prim,
        "primary_binom_p": binom_p, "primary_slot_is_max": slot_max,
    }
    summary["holdout"] = {
        "n": hold_n, "k": hold_k, "binom_p": hold_binom_p,
        "confirms": (outcome == "NEEDS_READING" and hold_n >= MIN_CANDIDATES
                     and hold_binom_p <= BINOM_DECISION),
    }

    # ----------------------------------------------------------- Write outputs
    os.makedirs(out, exist_ok=True)
    os.makedirs(os.path.join(out, "packets"), exist_ok=True)

    forms = load_forms(p_forms, needed_pins)

    def written(pin, para_index0, offset, token_id):
        """Written form for a selected token, with a bracketed normalized
        fallback when forms.tsv does not line up. Returns (text, aligned)."""
        para1 = para_index0 + 1
        wl = forms.get(pin, {}).get(para1)
        if wl is not None and 0 <= offset < len(wl):
            return wl[offset], True
        norm = index.get(token_id, ("", ""))[1]
        return "[" + norm + "]", False

    # Alignment audit over all selected tokens.
    aligned_tokens = 0
    misaligned_tokens = 0

    # Shuffle, then assign opaque packet ids so the packet reveals no slot,
    # source or ordering. The id -> source mapping lives only in key.tsv.
    rng_mask = random.Random(SEED)
    rng_mask.shuffle(streams_for_packet)
    for n, item in enumerate(streams_for_packet):
        item["pid"] = "S%06d" % n

    key_path = os.path.join(out, "key.tsv")
    read_path = os.path.join(out, "packets", "reading.tsv")
    with open(key_path, "w", encoding="utf-8") as kf, \
            open(read_path, "w", encoding="utf-8") as rf:
        kf.write("\t".join([
            "pid", "label", "slot", "half", "pin", "family", "panel", "lang",
            "split", "position", "paragraph", "offset", "norm_id", "abjad",
            "written",
        ]) + "\n")
        rf.write("id\tstream\n")  # written forms only; no source, no score
        for item in streams_for_packet:
            cand = item["cand"]
            words = []
            for pos, (i, o, w) in enumerate(item["picks"], start=1):
                text, ok = written(cand["pin"], i, o, w)
                if item["half"] == "full":  # count alignment once per token
                    if ok:
                        aligned_tokens += 1
                    else:
                        misaligned_tokens += 1
                abjad, norm = index.get(w, ("", ""))
                kf.write("\t".join([
                    item["pid"], item["label"], item["slot"], item["half"],
                    cand["pin"], cand["family"], cand["panel"], cand["lang"],
                    cand["split"], str(pos), str(i + 1), str(o), str(w), abjad,
                    text,
                ]) + "\n")
                words.append(text)
            rf.write(item["pid"] + "\t" + " ".join(words) + "\n")

    total_sel = aligned_tokens + misaligned_tokens
    summary["aligned"] = {
        "selected_tokens": total_sel,
        "aligned": aligned_tokens,
        "misaligned": misaligned_tokens,
        "fraction_aligned": (aligned_tokens / total_sel) if total_sel else None,
    }

    # candidates.tsv
    cpath = os.path.join(out, "candidates.tsv")
    with open(cpath, "w", encoding="utf-8") as cf:
        header = ["pin", "family", "panel", "lang", "split", "n_paras",
                  "refrain_len"]
        for s in SLOTS:
            header += [s + "_len", s + "_eligible", s + "_attested", s + "_p"]
        cf.write("\t".join(header) + "\n")
        for row in rows:
            cells = [row["pin"], row["family"], row["panel"], row["lang"],
                     row["split"], str(row["n_paras"]), str(row["refrain_len"])]
            for s in SLOTS:
                d = row["slot"].get(s)
                if d is None:
                    cells += ["", "", "", ""]
                else:
                    cells += [str(d["spine_len"]), str(d["eligible"]),
                              str(d["attested"]),
                              ("" if d["null_p"] is None else "%.6f" % d["null_p"])]
            cf.write("\t".join(cells) + "\n")

    # planted.tsv
    ppath = os.path.join(out, "planted.tsv")
    with open(ppath, "w", encoding="utf-8") as pf:
        pf.write("family\tlen\teligible\trun_attested\tscramble_attested\n")
        for r in planted_rows:
            pf.write("\t".join([
                r["family"], str(r["len"]), str(r["eligible"]),
                str(r["run_attested"]), str(r["scramble_attested"]),
            ]) + "\n")

    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
