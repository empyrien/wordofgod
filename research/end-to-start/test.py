#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ending-to-beginning letter-chain reading.  Offline, Python 3.9 standard library.

Usage (as the runner calls it):
    python3 -B test.py RAW OUT

RAW  : directory holding records.csv and forms.tsv (the other inventory files
       are not needed; this experiment uses no abjad values).
OUT  : output directory, created fresh.

The rule, controls, and selection are described in plan.md.  This script only
reads the two inputs, applies one frozen rule, and writes five output files.  It
changes nothing in RAW and makes no network or subprocess calls.
"""

import sys
import os
import csv
import json
import heapq
import hashlib
import unicodedata

# --------------------------------------------------------------------------- #
# Frozen configuration (echoed verbatim into summary.json).
# --------------------------------------------------------------------------- #
CONFIG = {
    "rule": "ending-to-beginning letter chain; one chain per paragraph; "
            "seed at word 1; each link is the nearest later word (index >= "
            "current+2) whose initial letter equals the current word's final "
            "letter; stay within the paragraph; no abjad, no wraparound.",
    "min_gap": 2,                 # next index >= current + min_gap (skip >=1 word)
    "seed_word": 1,               # 1-based; the chain always starts at word 1
    "show_words": 6,              # words shown per card
    "n_originals": 8,             # BB/BH chain candidates displayed
    "n_ab_controls": 4,           # AB (ordinary-composition) chain controls
    "n_intact": 6,                # consecutive-word positive controls
    "n_shuffled": 4,              # scrambled-span negative controls
    "intact_pool": 64,            # paragraphs retained to draw intact spans from
    "intact_min_paragraph": 12,   # min words in a paragraph used for an intact span
    "candidate_max_paragraph_words": 100,  # candidates come only from short/medium
                                  # paragraphs: a paragraph this short cannot host a
                                  # twelve-word whole-word step reading, so this is
                                  # the regime the experiment is about.
    "candidate_panels": ["BB", "BH"],
    "candidate_splits": ["0", "1", "2", "3"],
    "held_out_split": "4",        # BB/BH split 4 is reserved, reported only
    "control_panel": "AB",
    "salt": "chain-v1",
    "normalisation": "drop combining marks + tatweel(0640) + ZWJ/ZWNJ; keep "
                     "category Lo only; fold alef-variants->0627, "
                     "{0649,06CC}->064A, 06A9->0643, {0629,06C0,06C1,06C2,06C3}"
                     "->0647; keep persian 067E 0686 0698 06AF distinct.",
}

# --------------------------------------------------------------------------- #
# Normalisation.
# --------------------------------------------------------------------------- #
_FOLD = {}
for _cp in (0x0622, 0x0623, 0x0625, 0x0671, 0x0672, 0x0673, 0x0675):
    _FOLD[_cp] = "ا"            # alef family -> plain alef
for _cp in (0x0649, 0x06CC):
    _FOLD[_cp] = "ي"            # alef maqsura / farsi yeh -> arabic yeh
_FOLD[0x06A9] = "ك"             # farsi kaf -> arabic kaf
for _cp in (0x0629, 0x06C0, 0x06C1, 0x06C2, 0x06C3):
    _FOLD[_cp] = "ه"            # ta marbuta / heh variants -> heh
_DROP = {0x0640, 0x200C, 0x200D}     # tatweel, ZWNJ, ZWJ


def normword(token):
    """Return the normalised consonant skeleton of a written token."""
    out = []
    for ch in token:
        cp = ord(ch)
        if cp in _DROP:
            continue
        if unicodedata.combining(ch):
            continue
        if unicodedata.category(ch) != "Lo":
            continue
        out.append(_FOLD.get(cp, ch))
    return "".join(out)


def first_last(token):
    """(initial, final) normalised letters of a token, or (None, None)."""
    nf = normword(token)
    if not nf:
        return None, None
    return nf[0], nf[-1]


# --------------------------------------------------------------------------- #
# Deterministic digests (all randomness is reproducible, time-independent).
# --------------------------------------------------------------------------- #
def dig(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(str(p).encode("utf-8"))
        h.update(b"\x1f")
    return h.hexdigest()


def digint(*parts):
    return int(dig(*parts), 16)


def scramble(tokens, *salt):
    """Reproducible permutation of tokens that differs from the input order."""
    order = sorted(range(len(tokens)), key=lambda i: dig(i, tokens[i], *salt))
    perm = [tokens[i] for i in order]
    if perm == list(tokens) and len(tokens) > 1:
        order = order[1:] + order[:1]
        perm = [tokens[i] for i in order]
    return perm, order


# --------------------------------------------------------------------------- #
# The frozen walk.
# --------------------------------------------------------------------------- #
def chain_from_word1(toks, min_gap):
    """Indices (0-based) of the ending->beginning chain seeded at word 1."""
    n = len(toks)
    if n == 0:
        return []
    fl = [None] * n
    ll = [None] * n
    for i, t in enumerate(toks):
        fl[i], ll[i] = first_last(t)
    if ll[0] is None:
        return []
    chain = [0]
    cur = 0
    target = ll[0]
    while True:
        j = cur + min_gap
        found = -1
        while j < n:
            if fl[j] == target:
                found = j
                break
            j += 1
        if found < 0:
            break
        chain.append(found)
        cur = found
        target = ll[found]
    return chain


def bucket(length):
    return str(length) if length <= 9 else "10+"


# --------------------------------------------------------------------------- #
# Input parsing.
# --------------------------------------------------------------------------- #
def read_records(path):
    """pin -> (family, panel, lang, split, words)."""
    meta = {}
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            pin = (row.get("pin") or "").strip()
            if not pin:
                continue
            meta[pin] = (
                (row.get("family") or "").strip(),
                (row.get("panel") or "").strip(),
                (row.get("lang") or "").strip(),
                (row.get("split") or "").strip(),
                (row.get("words") or "").strip(),
            )
    return meta


def iter_paragraphs(path, hasher):
    """Yield (pin, paragraph_number, [written tokens]) from forms.tsv."""
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            hasher.update(line.encode("utf-8"))
            line = line.rstrip("\n").rstrip("\r")
            if not line.strip():
                continue
            fields = line.split("\t")
            if len(fields) < 3:
                continue
            pin = fields[0].strip()
            para = fields[1].strip()
            toks = [t for t in fields[2:] if t != ""]
            if not pin or not toks:
                continue
            yield pin, para, toks


# --------------------------------------------------------------------------- #
# Main.
# --------------------------------------------------------------------------- #
def main(raw_dir, out_dir):
    records_csv = os.path.join(raw_dir, "records.csv")
    forms_tsv = os.path.join(raw_dir, "forms.tsv")
    meta = read_records(records_csv)

    min_gap = CONFIG["min_gap"]
    show = CONFIG["show_words"]
    salt = CONFIG["salt"]

    # Per-family best (longest) chain, kept separately for authors and AB.
    authors_best = {}   # family -> record
    ab_best = {}        # family -> record
    # Bounded pool of BB/BH paragraphs to draw intact/shuffled spans from.
    intact_heap = []    # min-heap on -key (keeps the smallest keys)
    pool_counter = 0

    # Chain-length histograms (over all paragraphs, before the candidate cap).
    hist = {"BB_splits_0_3": {}, "BH_splits_0_3": {},
            "AB_all": {}, "BB_BH_heldout_split4": {}}

    totals = {
        "paragraphs_read": 0,
        "tokens_read": 0,
        "paragraphs_no_meta": 0,
        "paragraphs_other_panel": 0,
    }

    forms_hasher = hashlib.sha256()

    def note_best(store, family, rec):
        old = store.get(family)
        if old is None:
            store[family] = rec
            return
        if rec["length"] > old["length"]:
            store[family] = rec
        elif rec["length"] == old["length"] and rec["tie"] < old["tie"]:
            store[family] = rec

    for pin, para, toks in iter_paragraphs(forms_tsv, forms_hasher):
        totals["paragraphs_read"] += 1
        totals["tokens_read"] += len(toks)
        m = meta.get(pin)
        if m is None:
            totals["paragraphs_no_meta"] += 1
            continue
        family, panel, lang, split, _words = m

        chain = chain_from_word1(toks, min_gap)
        length = len(chain)

        heldout = (panel in ("BB", "BH") and split == CONFIG["held_out_split"])
        if heldout:
            hk = "BB_BH_heldout_split4"
        elif panel == "BB":
            hk = "BB_splits_0_3"
        elif panel == "BH":
            hk = "BH_splits_0_3"
        elif panel == "AB":
            hk = "AB_all"
        else:
            hk = None
        if hk is not None:
            b = bucket(length)
            hist[hk][b] = hist[hk].get(b, 0) + 1

        if panel not in ("BB", "BH", "AB"):
            totals["paragraphs_other_panel"] += 1
            continue

        cap = CONFIG["candidate_max_paragraph_words"]
        if length >= 1 and len(toks) <= cap:
            rec = {
                "pin": pin, "paragraph": para, "family": family,
                "panel": panel, "lang": lang, "split": split,
                "paragraph_words": len(toks),
                "indices": [i + 1 for i in chain],            # 1-based
                "tokens": [toks[i] for i in chain],           # written forms
                "length": length,
                "tie": dig(pin, para),
            }
            if panel == "AB":
                note_best(ab_best, family, rec)
            elif split in CONFIG["candidate_splits"]:
                note_best(authors_best, family, rec)

        # Intact pool: genuine BB/BH prose (not held out), short/medium, long enough.
        if (panel in ("BB", "BH") and not heldout
                and split in CONFIG["candidate_splits"]
                and CONFIG["intact_min_paragraph"] <= len(toks) <= cap):
            key = digint(pin, para, "intactpool")
            entry = (-key, pool_counter,
                     {"pin": pin, "paragraph": para, "family": family,
                      "panel": panel, "lang": lang, "split": split,
                      "tokens": list(toks)})
            pool_counter += 1
            if len(intact_heap) < CONFIG["intact_pool"]:
                heapq.heappush(intact_heap, entry)
            elif entry[0] > intact_heap[0][0]:   # smaller actual key
                heapq.heapreplace(intact_heap, entry)

    # ---- choose originals and AB controls (text-blind, by chain length) ---- #
    def rank(store):
        return sorted(store.values(),
                      key=lambda r: (-r["length"], r["tie"]))

    originals = [r for r in rank(authors_best) if r["length"] >= show][:CONFIG["n_originals"]]
    ab_controls = [r for r in rank(ab_best) if r["length"] >= show][:CONFIG["n_ab_controls"]]

    used_families = {r["family"] for r in originals} | {r["family"] for r in ab_controls}
    used_pp = {(r["pin"], r["paragraph"]) for r in originals} | \
              {(r["pin"], r["paragraph"]) for r in ab_controls}

    pool_sorted = [e[2] for e in sorted(intact_heap, key=lambda e: -e[0])]
    picked = []
    need = CONFIG["n_intact"] + CONFIG["n_shuffled"]
    for d in pool_sorted:
        if d["family"] in used_families:
            continue
        if (d["pin"], d["paragraph"]) in used_pp:
            continue
        picked.append(d)
        if len(picked) >= need:
            break
    intact_src = picked[:CONFIG["n_intact"]]
    shuffled_src = picked[CONFIG["n_intact"]:need]

    # ----------------------------- build cards ----------------------------- #
    items = []
    group_seq = 0

    def add(role, tokens, meta_fields, group=None):
        items.append({
            "role": role,
            "tokens": list(tokens),
            "text": " ".join(tokens),
            "meta": meta_fields,
            "group": group,
            "_ins": len(items),
        })

    # originals (shown opening) + their same-word reorder controls
    for r in originals:
        group_seq += 1
        g = group_seq
        shown = r["tokens"][:show]
        add("original", shown, {
            "pin": r["pin"], "paragraph": r["paragraph"], "family": r["family"],
            "panel": r["panel"], "lang": r["lang"], "split": r["split"],
            "paragraph_words": r["paragraph_words"],
            "shown_indices": r["indices"][:show],
            "chain_length": r["length"],
            "continuation_indices": r["indices"][show:],
            "continuation_tokens": r["tokens"][show:],
        }, group=g)
        perm_tokens, perm_order = scramble(shown, salt, "reorder", r["pin"], r["paragraph"])
        add("reorder", perm_tokens, {
            "pin": r["pin"], "paragraph": r["paragraph"], "family": r["family"],
            "panel": r["panel"], "lang": r["lang"], "split": r["split"],
            "shown_indices": r["indices"][:show],
            "permutation": perm_order,
        }, group=g)

    # AB matched-mechanism chain controls
    for r in ab_controls:
        shown = r["tokens"][:show]
        add("ab_chain", shown, {
            "pin": r["pin"], "paragraph": r["paragraph"], "family": r["family"],
            "panel": r["panel"], "lang": r["lang"], "split": r["split"],
            "paragraph_words": r["paragraph_words"],
            "shown_indices": r["indices"][:show],
            "chain_length": r["length"],
        })

    # intact positives (consecutive words) and shuffled negatives
    def span(d, tag):
        n = len(d["tokens"])
        last_start = n - show
        start = digint(d["pin"], d["paragraph"], tag) % (last_start + 1)
        toks = d["tokens"][start:start + show]
        idx = list(range(start + 1, start + show + 1))
        return toks, idx

    for d in intact_src:
        toks, idx = span(d, "intactstart")
        add("intact", toks, {
            "pin": d["pin"], "paragraph": d["paragraph"], "family": d["family"],
            "panel": d["panel"], "lang": d["lang"], "split": d["split"],
            "span_indices": idx,
        })
    for d in shuffled_src:
        toks, idx = span(d, "shufstart")
        perm_tokens, perm_order = scramble(toks, salt, "shuffled", d["pin"], d["paragraph"])
        add("shuffled", perm_tokens, {
            "pin": d["pin"], "paragraph": d["paragraph"], "family": d["family"],
            "panel": d["panel"], "lang": d["lang"], "split": d["split"],
            "span_indices": idx,
            "permutation": perm_order,
        })

    # ------------------------- shuffle and number -------------------------- #
    items.sort(key=lambda it: (dig(salt, "cardorder", it["text"]), it["_ins"]))
    for n, it in enumerate(items, start=1):
        it["card"] = n

    group_to_card = {it["group"]: it["card"]
                     for it in items if it["role"] == "original"}

    # ------------------------------ outputs -------------------------------- #
    os.makedirs(out_dir, exist_ok=True)

    cards = [{"card": it["card"], "text": it["text"]} for it in items]

    coordinates = []
    for it in items:
        mf = it["meta"]
        if it["role"] in ("original", "ab_chain"):
            idx = mf["shown_indices"]
        elif it["role"] == "reorder":
            idx = mf["shown_indices"]
        else:
            idx = mf["span_indices"]
        coordinates.append({
            "card": it["card"],
            "pin": mf["pin"],
            "paragraph": mf["paragraph"],
            "word_indices": idx,
            "order": "permuted" if it["role"] in ("reorder", "shuffled") else "source",
        })

    key = []
    continuations = []
    for it in items:
        mf = it["meta"]
        entry = {
            "card": it["card"],
            "role": it["role"],
            "pin": mf["pin"],
            "paragraph": mf["paragraph"],
            "family": mf["family"],
            "panel": mf["panel"],
            "lang": mf["lang"],
            "split": mf["split"],
        }
        if it["role"] == "original":
            entry["word_indices"] = mf["shown_indices"]
            entry["paragraph_words"] = mf["paragraph_words"]
            entry["chain_length"] = mf["chain_length"]
            entry["continuation_words"] = len(mf["continuation_tokens"])
            if mf["continuation_tokens"]:
                continuations.append({
                    "origin_card": it["card"],
                    "pin": mf["pin"],
                    "paragraph": mf["paragraph"],
                    "continuation_indices": mf["continuation_indices"],
                    "continuation_text": " ".join(mf["continuation_tokens"]),
                })
        elif it["role"] == "reorder":
            entry["source_card"] = group_to_card.get(it["group"])
            entry["word_indices"] = mf["shown_indices"]
            entry["permutation"] = mf["permutation"]
        elif it["role"] == "ab_chain":
            entry["word_indices"] = mf["shown_indices"]
            entry["paragraph_words"] = mf["paragraph_words"]
            entry["chain_length"] = mf["chain_length"]
        elif it["role"] == "intact":
            entry["word_indices"] = mf["span_indices"]
        elif it["role"] == "shuffled":
            entry["word_indices"] = mf["span_indices"]
            entry["permutation"] = mf["permutation"]
        key.append(entry)

    role_counts = {}
    for it in items:
        role_counts[it["role"]] = role_counts.get(it["role"], 0) + 1

    short_originals = sum(
        1 for it in items
        if it["role"] == "original" and it["meta"]["paragraph_words"] < 40
    )
    orig_sizes = sorted(it["meta"]["paragraph_words"]
                        for it in items if it["role"] == "original")

    summary = {
        "experiment": "ending-to-beginning letter chain",
        "config": CONFIG,
        "inputs": {
            "records_csv_sha256": _file_sha(records_csv),
            "forms_tsv_content_sha256": forms_hasher.hexdigest(),
            "records_with_metadata": len(meta),
        },
        "corpus": totals,
        "chain_length_histograms": hist,
        "families_with_a_chain": {
            "BB_BH_splits_0_3": len(authors_best),
            "AB": len(ab_best),
        },
        "selection": {
            "originals_chosen": len(originals),
            "ab_controls_chosen": len(ab_controls),
            "intact_chosen": len(intact_src),
            "shuffled_chosen": len(shuffled_src),
            "originals_from_short_paragraphs_lt40w": short_originals,
            "originals_paragraph_words_sorted": orig_sizes,
            "longest_original_chain": max((r["length"] for r in originals), default=0),
            "originals_with_withheld_continuation": len(continuations),
        },
        "role_counts": role_counts,
        "total_cards": len(items),
        "distinct_card_texts": len(set(it["text"] for it in items)),
        "note": "summary contains no card text and no card-number->role map; "
                "those are in key.json. If distinct_card_texts < total_cards, "
                "some 6-token strings collided and were left as separate cards.",
    }

    _write_json(os.path.join(out_dir, "cards.json"), cards)
    _write_json(os.path.join(out_dir, "coordinates.json"), coordinates)
    _write_json(os.path.join(out_dir, "key.json"), key)
    _write_json(os.path.join(out_dir, "continuations.json"), continuations)
    _write_json(os.path.join(out_dir, "summary.json"), summary)

    print("wrote %d cards to %s" % (len(items), out_dir))


def _file_sha(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
    except OSError:
        return None
    return h.hexdigest()


def _write_json(path, obj):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.stderr.write("usage: python3 -B test.py RAW OUT\n")
        sys.exit(2)
    main(sys.argv[1], sys.argv[2])
