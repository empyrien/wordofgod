#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Frozen screen for the rule described in plan.md (same folder).

Rule (one route): within a single Bahá'u'lláh paragraph, keep only the tokens
that carry an attached pronoun of one grammatical person (detected by a fixed
suffix table on the normalized form), skipping untagged words; a maximal run of
such tokens sharing one person, bounded by a change of speaker or the paragraph
edge, is a candidate "person-run".  Direction is NOT assumed: the run is
delivered in its own left-to-right order, and reverse / permuted / person-ordered
variants are only controls or arms, scored identically and counted as routes.

This program does machine screening and packaging only.  It asserts no reading.
Meaning is decided downstream by independent blind readers from cards.json.

Invocation (by the supplied runner):  python3 -B test.py RAW OUT

Inputs under RAW:
  records.csv       header pin,family,panel,lang,split,words,paragraphs,unknown
  forms.tsv         no header; pin \\t para \\t written_token \\t ... (marks kept)
  forms-index.tsv   no header; integer_id \\t abjad \\t normalized_word
  records.tsv       space delimited, no header;
                    pin family lang split n end1..endN totalTokens id1..idT

Outputs written fresh under OUT:
  summary.json      parameters, seed, denominators, screen distributions
  coordinates.csv   per card: positions only, NO text
  key.json          PRIVATE unblinding key
  cards.json        shuffled numbered original-script cards (the blind packet)
  continuation.json withheld continuations, keyed privately (kept apart)

Standard library only.  No network, no subprocess, no imports from this study.
"""

import csv
import hashlib
import json
import math
import os
import sys
from collections import defaultdict

# --------------------------------------------------------------------------- #
# Frozen parameters (see plan.md; do not tune after seeing data).
# --------------------------------------------------------------------------- #
RULE_VERSION = "person-run/forward/arabic v1"
SEED = 20261224

PRIMARY_PANEL = "BH"           # candidates only from Bahá'u'lláh
PRIMARY_LANG = "ar"            # Arabic is the primary run
TEST_SPLITS = {"0", "1", "2", "3"}   # split 4 reserved, reported separately

RUN_MIN, RUN_MAX = 4, 9        # tagged-token count per person-run
SPAN_FACTOR = 1.5              # span >= ceil(SPAN_FACTOR * count): must skip words
MAX_SINGLE_WORD_FRACTION = 0.5 # no single word fills more than half a run
MIN_STEM = 2                   # letters left after removing a clitic suffix (ar)
MIN_STEM_FA = 2

TARGET_CORES = 28              # aim; floor 24, ceiling 40
FLOOR_CORES = 24
CEIL_CORES = 40
MAX_PER_FAMILY = 2

N_PERMUTATIONS = 3             # permutation controls per core (perm1 carded)
CONTINUATION_LEN = 8           # withheld tokens after a core
RESERVOIR_CAP = 200            # prose-control windows kept per (lang, length)

# Families that supplied the study notes; excluded from the candidate pool.
EXCLUDED_FAMILIES = {
    "BB00005", "BH00181", "BB00485", "BB00038", "BB00055", "BB00247",
}

# Carded roles form the blind packet; the rest are scored but not shown.
CARDED_ROLES = ("core_forward", "core_reverse", "perm1", "prose", "altsuffix")

# Arabic attached-pronoun suffixes (person 1/2/3), longest first within a person.
AR_SUFFIXES = [
    ("نا", 1), ("ني", 1), ("ي", 1),          # نا، ني، ي
    ("كما", 2), ("كم", 2),
    ("كن", 2), ("ك", 2),                               # كما، كم، كن، ك
    ("هما", 3), ("هم", 3), ("هن", 3),
    ("ها", 3), ("ه", 3),                               # هما، هم، هن، ها، ه
]
# Persian plural clitics only (singular م/ت/ش are too ambiguous); exploratory.
FA_SUFFIXES = [
    ("مان", 1),   # مان  our
    ("تان", 2),   # تان  your
    ("شان", 3),   # شان  their
]
# Words never tagged (common forms that merely end in a clitic letter).
AR_STOP = {
    "الله",            # الله
    "هذا", "هذه", "هؤلاء",
    "التي", "الذي",
    "هو", "هي",
    "في", "علي", "الي",
}
FA_STOP = set()

# Final letters that appear at the end of a clitic suffix (excluded as the
# alternative-suffix control letter).
AR_CLITIC_FINALS = set("ايمنكه")  # ا ي م ن ك ه


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
def stable_key(*parts):
    h = hashlib.blake2b(("|".join(str(p) for p in parts)).encode("utf-8"),
                        digest_size=8)
    return h.hexdigest()


def build_suffix_index(suffixes):
    """Index clitic suffixes by last character for fast lookup; longest first."""
    by_last = defaultdict(list)
    for suf, person in suffixes:
        by_last[suf[-1]].append((suf, person))
    for last in by_last:
        by_last[last].sort(key=lambda sp: len(sp[0]), reverse=True)
    return by_last


AR_INDEX = build_suffix_index(AR_SUFFIXES)
FA_INDEX = build_suffix_index(FA_SUFFIXES)


def tag_person(norm, lang):
    """Return 1/2/3 for a detected attached pronoun, else 0. Crude proxy."""
    if not norm:
        return 0
    if lang == "ar":
        if norm in AR_STOP:
            return 0
        for suf, person in AR_INDEX.get(norm[-1], ()):
            if norm.endswith(suf) and len(norm) - len(suf) >= MIN_STEM:
                return person
        return 0
    if lang == "fa":
        if norm in FA_STOP:
            return 0
        for suf, person in FA_INDEX.get(norm[-1], ()):
            if norm.endswith(suf) and len(norm) - len(suf) >= MIN_STEM_FA:
                return person
        return 0
    return 0


def parse_records_tsv_line(line):
    """Return (pin, family, lang, split, endings, total, ids) or None."""
    f = line.split()
    if len(f) < 6:
        return None
    try:
        pin, family, lang, split = f[0], f[1], f[2], f[3]
        n = int(f[4])
        if n < 0 or len(f) < 5 + n + 1:
            return None
        endings = [int(x) for x in f[5:5 + n]]
        idx = 5 + n
        total = int(f[idx])
        ids = f[idx + 1:idx + 1 + total]
        if len(ids) != total:
            return None
        ids = [int(x) for x in ids]
    except (ValueError, IndexError):
        return None
    if endings and endings[-1] != total:
        return None
    if not endings and total != 0:
        return None
    return pin, family, lang, split, endings, total, ids


def paragraphs_from(endings, ids):
    """Yield (para_1based, start_global0, token_ids) for each paragraph."""
    prev = 0
    for p, e in enumerate(endings, start=1):
        yield p, prev, ids[prev:e]
        prev = e


def dist_stats(values):
    if not values:
        return {"n": 0}
    s = sorted(values)
    n = len(s)
    mid = n // 2
    median = s[mid] if n % 2 else (s[mid - 1] + s[mid]) / 2.0
    return {"n": n, "min": round(s[0], 4), "median": round(median, 4),
            "mean": round(sum(s) / n, 4), "max": round(s[-1], 4)}


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #
def load_panels(records_csv):
    """pin -> panel, from records.csv (the authoritative panel field)."""
    panel = {}
    with open(records_csv, "r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            pin = (row.get("pin") or "").strip()
            if pin:
                panel[pin] = (row.get("panel") or "").strip()
    return panel


def load_norms(forms_index):
    """integer_id -> normalized_word (needed to tag every eligible token)."""
    id2norm = {}
    with open(forms_index, "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            try:
                tid = int(parts[0])
            except ValueError:
                continue
            id2norm[tid] = parts[2]
    return id2norm


# --------------------------------------------------------------------------- #
# Pass 1a: find qualifying person-runs, build the prose reservoir and the
# final-letter frequencies, without storing whole paragraphs.
# --------------------------------------------------------------------------- #
def pass1a(records_tsv, panel, id2norm, rng_seed):
    import random
    rez_rng = random.Random(rng_seed ^ 0x9E3779B9)

    runs = []                       # light records for all qualifying runs
    reservoir = defaultdict(list)   # (lang,L) -> list of windows
    rez_seen = defaultdict(int)
    final_counts = defaultdict(int) # ar final-letter frequency
    person_counts = defaultdict(int)

    stats = {"records": 0, "malformed": 0, "eligible_records": 0,
             "runs_primary": 0, "runs_split4": 0, "runs_fa": 0}

    with open(records_tsv, "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            stats["records"] += 1
            parsed = parse_records_tsv_line(line)
            if parsed is None:
                stats["malformed"] += 1
                continue
            pin, family, lang, split, endings, total, ids = parsed
            if panel.get(pin, "") != PRIMARY_PANEL:
                continue
            if family in EXCLUDED_FAMILIES:
                continue
            is_ar = (lang == "ar")
            is_fa = (lang == "fa")
            if not (is_ar or is_fa):
                continue
            stats["eligible_records"] += 1

            # count final letters (Arabic only, for the alternative-suffix letter)
            if is_ar:
                for tid in ids:
                    nm = id2norm.get(tid)
                    if nm:
                        final_counts[nm[-1]] += 1

            for p, start, pids in paragraphs_from(endings, ids):
                # tagged tokens in this paragraph, in order
                tagged = []  # (winpos1based, globalpos, person, normid)
                for k, tid in enumerate(pids):
                    nm = id2norm.get(tid, "")
                    person = tag_person(nm, lang)
                    if person:
                        if is_ar:
                            person_counts[person] += 1
                        tagged.append((k + 1, start + k, person, tid))
                if len(tagged) < RUN_MIN:
                    continue
                # segment into maximal same-person runs
                seg = []
                i = 0
                while i < len(tagged):
                    j = i + 1
                    while j < len(tagged) and tagged[j][2] == tagged[i][2]:
                        j += 1
                    seg.append(tagged[i:j])
                    i = j
                for si, run in enumerate(seg):
                    count = len(run)
                    if not (RUN_MIN <= count <= RUN_MAX):
                        continue
                    span = run[-1][0] - run[0][0] + 1
                    if span < math.ceil(SPAN_FACTOR * count):
                        continue
                    idcount = defaultdict(int)
                    for (_, _, _, tid) in run:
                        idcount[tid] += 1
                    if max(idcount.values()) > MAX_SINGLE_WORD_FRACTION * count:
                        continue
                    neigh = seg[si + 1] if si + 1 < len(seg) else None
                    neigh_ids = [t[3] for t in neigh[:RUN_MAX]] if neigh else None
                    neigh_win = [t[0] for t in neigh[:RUN_MAX]] if neigh else None
                    rec = {
                        "pin": pin, "family": family, "lang": lang,
                        "split": split, "para": p, "person": run[0][2],
                        "count": count, "span": span,
                        "winpos": [t[0] for t in run],
                        "global": [t[1] for t in run],
                        "ids": [t[3] for t in run],
                        "neigh_ids": neigh_ids, "neigh_win": neigh_win,
                        "key": stable_key(pin, p, run[0][0], count),
                    }
                    runs.append(rec)
                    if is_fa:
                        stats["runs_fa"] += 1
                    elif split in TEST_SPLITS:
                        stats["runs_primary"] += 1
                    else:
                        stats["runs_split4"] += 1

            # offer one prose window per length to the reservoir (eligible rec)
            para_list = list(paragraphs_from(endings, ids))
            for L in range(RUN_MIN, RUN_MAX + 1):
                ok = [(pp, st, toks) for (pp, st, toks) in para_list
                      if len(toks) >= L]
                if not ok:
                    continue
                pp, st, toks = ok[rez_rng.randrange(len(ok))]
                s0 = rez_rng.randrange(0, len(toks) - L + 1)
                entry = (pin, pp, s0, L, tuple(toks[s0:s0 + L]))
                key = (lang, L)
                rez_seen[key] += 1
                bucket = reservoir[key]
                if len(bucket) < RESERVOIR_CAP:
                    bucket.append(entry)
                else:
                    jj = rez_rng.randrange(rez_seen[key])
                    if jj < RESERVOIR_CAP:
                        bucket[jj] = entry

    return runs, reservoir, final_counts, person_counts, stats


def choose_alt_letter(final_counts, person_counts):
    """Non-clitic final letter whose corpus frequency is closest to the mean
    per-person tagged-token count (frequency-matched; fixed, not tuned)."""
    if not final_counts:
        return None
    if person_counts:
        target = sum(person_counts.values()) / float(len(person_counts))
    else:
        target = sum(final_counts.values()) / float(len(final_counts))
    best, best_d = None, None
    for letter, c in sorted(final_counts.items()):
        if letter in AR_CLITIC_FINALS:
            continue
        d = abs(c - target)
        if best_d is None or d < best_d or (d == best_d and letter < best):
            best, best_d = letter, d
    return best


# --------------------------------------------------------------------------- #
# Selection of cores
# --------------------------------------------------------------------------- #
def select_cores(runs):
    primary = [r for r in runs
               if r["lang"] == PRIMARY_LANG and r["split"] in TEST_SPLITS]
    primary.sort(key=lambda r: r["key"])
    chosen, per_family = [], defaultdict(int)
    for r in primary:
        if len(chosen) >= TARGET_CORES:
            break
        if per_family[r["family"]] >= MAX_PER_FAMILY:
            continue
        per_family[r["family"]] += 1
        chosen.append(r)
    return chosen, len(primary)


# --------------------------------------------------------------------------- #
# Pass 1b: for the records that contributed a selected core, fetch the core
# paragraph's full id list (for the alternative-suffix control), the record
# endings (to validate against forms.tsv) and continuation ids.
# --------------------------------------------------------------------------- #
def pass1b(records_tsv, needed_pins):
    data = {}  # pin -> {"endings","total","paras":{p:ids}}
    if not needed_pins:
        return data
    with open(records_tsv, "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            parsed = parse_records_tsv_line(line)
            if parsed is None:
                continue
            pin, family, lang, split, endings, total, ids = parsed
            if pin not in needed_pins:
                continue
            paras = {p: toks for (p, st, toks) in paragraphs_from(endings, ids)}
            data[pin] = {"endings": endings, "total": total, "paras": paras,
                         "ids": ids}
    return data


# --------------------------------------------------------------------------- #
# Build sequences (cores, arms, controls) as lists of normalized ids.
# --------------------------------------------------------------------------- #
def build_sequences(cores, recdata, reservoir, alt_letter, id2norm, rng_seed):
    import random
    items = []          # each: dict(role, cid, lang, pin, para, winpos, ids,
                        #            perm, continuation_id)
    dropped = []
    for idx, core in enumerate(cores):
        cid = "c%02d" % idx
        pin, p, lang = core["pin"], core["para"], core["lang"]
        rd = recdata.get(pin)
        if rd is None or p not in rd["paras"]:
            dropped.append({"cid": cid, "reason": "no_record_data"})
            continue
        para_ids = rd["paras"][p]
        core_ids = list(core["ids"])
        core_win = list(core["winpos"])
        core_rng = random.Random(int(stable_key(rng_seed, cid), 16) & 0xFFFFFFFF)

        last_global = max(core["global"])
        cont_id = "k" + stable_key(pin, p, last_global)[:12]

        base = {"cid": cid, "lang": lang, "pin": pin, "para": p,
                "person": core["person"], "continuation_id": cont_id,
                "last_global": last_global}

        # core forward + reverse + permutations
        items.append(dict(base, role="core_forward", winpos=core_win,
                          ids=core_ids, perm=list(range(len(core_ids)))))
        rev = list(range(len(core_ids)))[::-1]
        items.append(dict(base, role="core_reverse",
                          winpos=[core_win[i] for i in rev],
                          ids=[core_ids[i] for i in rev], perm=rev))
        for pn in range(1, N_PERMUTATIONS + 1):
            order = list(range(len(core_ids)))
            core_rng.shuffle(order)
            items.append(dict(base, role="perm%d" % pn,
                              winpos=[core_win[i] for i in order],
                              ids=[core_ids[i] for i in order], perm=order))

        # person-ordered arms (only when a neighbouring run exists); scored,
        # counted as routes, not carded.
        if core["neigh_ids"]:
            pair_win = core_win + list(core["neigh_win"])
            pair_ids = core_ids + list(core["neigh_ids"])
            # neighbour person comes from its ids via tagging (recompute)
            npid = [tag_person(id2norm.get(tid, ""), lang)
                    for tid in core["neigh_ids"]]
            pair_person = [core["person"]] * len(core_ids) + npid
            order_asc = sorted(range(len(pair_ids)),
                               key=lambda i: (pair_person[i] or 9, i))
            order_desc = sorted(range(len(pair_ids)),
                                key=lambda i: (-(pair_person[i] or 0), i))
            items.append(dict(base, role="person_123",
                              winpos=[pair_win[i] for i in order_asc],
                              ids=[pair_ids[i] for i in order_asc],
                              perm=order_asc))
            items.append(dict(base, role="person_321",
                              winpos=[pair_win[i] for i in order_desc],
                              ids=[pair_ids[i] for i in order_desc],
                              perm=order_desc))

        # alternative-suffix control (same paragraph, non-pronoun final letter)
        if alt_letter is not None:
            cand = []
            for k, tid in enumerate(para_ids):
                nm = id2norm.get(tid, "")
                if (len(nm) >= 3 and nm.endswith(alt_letter)
                        and nm not in AR_STOP and tag_person(nm, lang) == 0):
                    cand.append((k + 1, tid))
            start_win = core_win[0]
            at_after = [c for c in cand if c[0] >= start_win]
            seq = (at_after + cand)  # prefer positions at/after the core start
            if len(seq) >= len(core_ids):
                sel = seq[:len(core_ids)]
                sel.sort(key=lambda c: c[0])
                items.append(dict(base, role="altsuffix",
                                  winpos=[c[0] for c in sel],
                                  ids=[c[1] for c in sel],
                                  perm=list(range(len(sel)))))

        # matched prose control (contiguous window, different record)
        L = len(core_ids)
        pool = [e for e in reservoir.get((lang, L), []) if e[0] != pin]
        if pool:
            e = pool[core_rng.randrange(len(pool))]
            items.append(dict(base, role="prose", prose_src=e,
                              winpos=list(range(e[2] + 1, e[2] + 1 + L)),
                              ids=list(e[4]), perm=list(range(L)),
                              pin=e[0], para=e[1]))
    return items, dropped


# --------------------------------------------------------------------------- #
# Pass 2: count only the unigrams and bigrams that appear in our sequences,
# bucketed by language, across the whole corpus.
# --------------------------------------------------------------------------- #
def pass2_counts(records_tsv, items):
    pairs = {"ar": set(), "fa": set()}
    units = {"ar": set(), "fa": set()}
    for it in items:
        lang = it["lang"]
        ids = it["ids"]
        for x in ids:
            units[lang].add(x)
        for a, b in zip(ids, ids[1:]):
            pairs[lang].add((a, b))
    bg = {"ar": defaultdict(int), "fa": defaultdict(int)}
    ug = {"ar": defaultdict(int), "fa": defaultdict(int)}
    want_pairs = {k: v for k, v in pairs.items() if v}
    want_units = {k: v for k, v in units.items() if v}
    if not want_pairs and not want_units:
        return bg, ug
    with open(records_tsv, "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            parsed = parse_records_tsv_line(line)
            if parsed is None:
                continue
            pin, family, lang, split, endings, total, ids = parsed
            if lang not in ("ar", "fa"):
                continue
            wp = want_pairs.get(lang)
            wu = want_units.get(lang)
            if wu:
                ugl = ug[lang]
                for x in ids:
                    if x in wu:
                        ugl[x] += 1
            if wp:
                bgl = bg[lang]
                for p, st, toks in paragraphs_from(endings, ids):
                    for a, b in zip(toks, toks[1:]):
                        pr = (a, b)
                        if pr in wp:
                            bgl[pr] += 1
    return bg, ug


def score_sequence(ids, lang, bg, ug, vocab):
    if len(ids) < 2:
        return 0.0, 0.0
    bgl, ugl = bg[lang], ug[lang]
    attested = 0
    logp = 0.0
    alpha = 1.0
    for a, b in zip(ids, ids[1:]):
        c = bgl.get((a, b), 0)
        if c >= 1:
            attested += 1
        denom = ugl.get(a, 0) + alpha * vocab
        logp += math.log((c + alpha) / denom) if denom > 0 else 0.0
    npairs = len(ids) - 1
    return attested / npairs, logp / npairs


# --------------------------------------------------------------------------- #
# Written-form rendering (original script, marks preserved) from forms.tsv.
# --------------------------------------------------------------------------- #
def collect_written(forms_tsv, full_pins, para_rows):
    """Return {(pin,para): [written tokens]} for the pins/rows we need."""
    out = {}
    want_pins = set(full_pins)
    want_rows = set(para_rows)
    with open(forms_tsv, "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            pin = parts[0]
            try:
                para = int(parts[1])
            except ValueError:
                continue
            toks = parts[2:]
            if not toks:
                continue
            if pin in want_pins or (pin, para) in want_rows:
                out[(pin, para)] = toks
    return out


def global_written(pin, recdata, written):
    """Concatenate a record's paragraphs in order; None if misaligned."""
    rd = recdata.get(pin)
    if rd is None:
        return None
    gw = []
    n = len(rd["endings"])
    for p in range(1, n + 1):
        row = written.get((pin, p))
        if row is None:
            return None
        gw.extend(row)
    if len(gw) != rd["total"]:
        return None
    return gw


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main(argv):
    if len(argv) < 3:
        sys.stderr.write("usage: python3 -B test.py RAW OUT\n")
        return 2
    raw, out = argv[1], argv[2]
    os.makedirs(out, exist_ok=True)

    records_csv = os.path.join(raw, "records.csv")
    forms_tsv = os.path.join(raw, "forms.tsv")
    forms_index = os.path.join(raw, "forms-index.tsv")
    records_tsv = os.path.join(raw, "records.tsv")

    summary = {"rule_version": RULE_VERSION, "seed": SEED,
               "parameters": {
                   "panel": PRIMARY_PANEL, "lang": PRIMARY_LANG,
                   "test_splits": sorted(TEST_SPLITS),
                   "run_min": RUN_MIN, "run_max": RUN_MAX,
                   "span_factor": SPAN_FACTOR,
                   "max_single_word_fraction": MAX_SINGLE_WORD_FRACTION,
                   "target_cores": TARGET_CORES, "max_per_family": MAX_PER_FAMILY,
                   "n_permutations": N_PERMUTATIONS,
                   "continuation_len": CONTINUATION_LEN,
                   "excluded_families": sorted(EXCLUDED_FAMILIES),
                   "carded_roles": list(CARDED_ROLES)},
               "note": ("Machine screening and packaging only. No reading is "
                        "asserted. Blind packet = cards.json; coordinates.csv, "
                        "key.json and this file are for investigators only.")}

    for pth in (records_csv, forms_tsv, forms_index, records_tsv):
        if not os.path.exists(pth):
            summary["error"] = "missing input: %s" % os.path.basename(pth)
            _write_json(os.path.join(out, "summary.json"), summary)
            _write_json(os.path.join(out, "key.json"), {})
            _write_json(os.path.join(out, "cards.json"), [])
            _write_json(os.path.join(out, "continuation.json"), {})
            _write_coordinates(os.path.join(out, "coordinates.csv"), [])
            return 0

    panel = load_panels(records_csv)
    id2norm = load_norms(forms_index)
    vocab = max(1, len(id2norm))

    runs, reservoir, final_counts, person_counts, s1 = pass1a(
        records_tsv, panel, id2norm, SEED)
    alt_letter = choose_alt_letter(final_counts, person_counts)

    cores, n_primary = select_cores(runs)
    needed_pins = {c["pin"] for c in cores}
    recdata = pass1b(records_tsv, needed_pins)

    items, dropped = build_sequences(cores, recdata, reservoir, alt_letter,
                                     id2norm, SEED)

    # written forms: all paragraphs of core pins (for rendering + continuation)
    # plus the single rows backing each prose window.
    para_rows = set()
    for it in items:
        if it["role"] == "prose":
            para_rows.add((it["pin"], it["para"]))
    written = collect_written(forms_tsv, needed_pins, para_rows)
    gw_cache = {}
    for pin in needed_pins:
        gw_cache[pin] = global_written(pin, recdata, written)

    # score everything
    bg, ug = pass2_counts(records_tsv, items)
    for it in items:
        ar_, lp_ = score_sequence(it["ids"], it["lang"], bg, ug, vocab)
        it["attested_rate"] = round(ar_, 4)
        it["logprob"] = round(lp_, 4)

    # render written text for each item; drop any that cannot be rendered
    renderable = []
    render_dropped = []
    for it in items:
        text = _render(it, recdata, gw_cache, written)
        if text is None:
            render_dropped.append({"cid": it["cid"], "role": it["role"],
                                   "reason": "render_failed"})
            continue
        it["text"] = text
        renderable.append(it)

    # continuations (withheld), one per renderable core_forward
    continuations = {}
    for it in renderable:
        if it["role"] != "core_forward":
            continue
        gw = gw_cache.get(it["pin"])
        if not gw:
            continue
        g = it["last_global"]
        cont = gw[g + 1:g + 1 + CONTINUATION_LEN]
        if cont:
            continuations[it["continuation_id"]] = {"text": " ".join(cont),
                                                    "tokens": len(cont)}

    # assemble cards (carded roles only), shuffle, number
    import random
    shuffler = random.Random(SEED ^ 0x5DEECE66)
    carded = [it for it in renderable if it["role"] in CARDED_ROLES]
    order = list(range(len(carded)))
    shuffler.shuffle(order)

    cards, key, coords = [], {}, []
    for new_num, oi in enumerate(order, start=1):
        it = carded[oi]
        cards.append({"card": new_num, "text": it["text"]})
        key[str(new_num)] = {
            "group": it["cid"], "role": it["role"], "lang": it["lang"],
            "source_pin": it["pin"], "paragraph": it["para"],
            "person": it.get("person"),
            "permutation": it.get("perm"),
            "attested_rate": it["attested_rate"], "logprob": it["logprob"],
            "continuation_id": (it["continuation_id"]
                                if it["role"] == "core_forward" else None),
        }
        coords.append({
            "card": new_num, "role": it["role"], "pin": it["pin"],
            "lang": it["lang"], "paragraph": it["para"],
            "token_indices": ";".join(str(w) for w in it["winpos"]),
            "length": len(it["ids"]),
        })

    # scored-but-not-carded arms recorded in summary for route counting
    scored_arms = defaultdict(list)
    by_role_scores = defaultdict(list)
    for it in renderable:
        by_role_scores[it["role"]].append(it["attested_rate"])
        scored_arms[it["role"]].append(it["cid"])

    # direction tallies among core_forward vs matched comparators
    fwd = {it["cid"]: it for it in renderable if it["role"] == "core_forward"}
    rev = {it["cid"]: it for it in renderable if it["role"] == "core_reverse"}
    perms = defaultdict(list)
    for it in renderable:
        if it["role"].startswith("perm"):
            perms[it["cid"]].append(it["attested_rate"])
    prose = {it["cid"]: it for it in renderable if it["role"] == "prose"}
    altx = {it["cid"]: it for it in renderable if it["role"] == "altsuffix"}

    tally = {"cores_rendered": len(fwd), "forward_gt_reverse": 0,
             "forward_gt_perm_mean": 0, "forward_gt_prose": 0,
             "forward_gt_altsuffix": 0,
             "forward_strict_beats_reverse_and_perm": 0}
    for cid, f in fwd.items():
        fa = f["attested_rate"]
        beat_rev = cid in rev and fa > rev[cid]["attested_rate"]
        pm = (sum(perms[cid]) / len(perms[cid])) if perms.get(cid) else None
        beat_perm = pm is not None and fa > pm
        if beat_rev:
            tally["forward_gt_reverse"] += 1
        if beat_perm:
            tally["forward_gt_perm_mean"] += 1
        if cid in prose and fa > prose[cid]["attested_rate"]:
            tally["forward_gt_prose"] += 1
        if cid in altx and fa > altx[cid]["attested_rate"]:
            tally["forward_gt_altsuffix"] += 1
        if beat_rev and beat_perm:
            tally["forward_strict_beats_reverse_and_perm"] += 1

    summary["denominators"] = {
        "records_seen": s1["records"], "malformed_records": s1["malformed"],
        "eligible_bh_records": s1["eligible_records"],
        "qualifying_runs_primary_ar": s1["runs_primary"],
        "qualifying_runs_split4_ar": s1["runs_split4"],
        "qualifying_runs_fa_exploratory": s1["runs_fa"],
        "primary_runs_available": n_primary,
        "cores_selected": len(cores),
        "cores_rendered": len(fwd),
        "below_floor": len(cores) < FLOOR_CORES,
        "cards_emitted": len(cards),
        "continuations_withheld": len(continuations),
        "dropped_before_build": dropped,
        "dropped_render": render_dropped,
    }
    summary["alt_suffix_letter"] = alt_letter
    summary["routes_scored"] = {r: len(v) for r, v in scored_arms.items()}
    summary["screen_attested_rate_by_role"] = {
        r: dist_stats(v) for r, v in by_role_scores.items()}
    summary["direction_tally"] = tally
    summary["interpretation"] = (
        "A 'lead' (not a result) would need forward to strictly beat both "
        "reverse and the permutation mean for >=70% of rendered cores AND a "
        "majority of independent blind readers to prefer the forward order. "
        "Given Series 149/188/219, the pre-registered expectation is null.")

    _write_json(os.path.join(out, "summary.json"), summary)
    _write_json(os.path.join(out, "key.json"), key)
    _write_json(os.path.join(out, "cards.json"), cards)
    _write_json(os.path.join(out, "continuation.json"), continuations)
    _write_coordinates(os.path.join(out, "coordinates.csv"), coords)
    return 0


def _render(it, recdata, gw_cache, written):
    """Original-script text for an item, or None if it cannot be rendered."""
    if it["role"] == "prose":
        row = written.get((it["pin"], it["para"]))
        if row is None:
            return None
        e = it["prose_src"]
        s0, L = e[2], e[3]
        if s0 + L > len(row):
            return None
        return " ".join(row[s0:s0 + L])
    gw = gw_cache.get(it["pin"])
    if not gw:
        return None
    rd = recdata.get(it["pin"])
    if rd is None:
        return None
    # winpos are 1-based positions inside paragraph it["para"]
    endings = rd["endings"]
    p = it["para"]
    pstart = endings[p - 2] if p >= 2 else 0
    toks = []
    for w in it["winpos"]:
        g = pstart + (w - 1)
        if g < 0 or g >= len(gw):
            return None
        toks.append(gw[g])
    return " ".join(toks)


def _write_json(path, obj):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")


def _write_coordinates(path, rows):
    fields = ["card", "role", "pin", "lang", "paragraph",
              "token_indices", "length"]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for r in sorted(rows, key=lambda x: x["card"]):
            writer.writerow(r)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except Exception as exc:  # never crash the runner; report instead
        try:
            out = sys.argv[2] if len(sys.argv) > 2 else "."
            os.makedirs(out, exist_ok=True)
            with open(os.path.join(out, "summary.json"), "w",
                      encoding="utf-8") as fh:
                json.dump({"error": repr(exc)}, fh, ensure_ascii=False, indent=2)
                fh.write("\n")
        finally:
            sys.exit(1)
