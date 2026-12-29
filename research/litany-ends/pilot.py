#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rhyme-spine pilot: extract the end-words of rhymed litanies and build a blind,
matched-placebo packet for human reading. See thesis.md.

Offline. Python 3.9 standard library only. No network, no subprocess, no imports
from outside this study.

The supplied runner calls:   python3 -B pilot.py RAW OUT

RAW  : directory holding records.csv and forms.tsv.
       (records.tsv and forms-index.tsv exist but are NOT used: this procedure uses
        no abjad value and no arithmetic, only written words and paragraph order.)
OUT  : output directory (created if absent).

What it does, with no tunable threshold:
  * A paragraph's rhyme key = last two "base" letters of its final written word, after
    stripping marks (code points listed in STRIP/MAP below). The key is used only to
    group; the text shown to readers keeps every written mark.
  * A record qualifies if its longest run of CONSECUTIVE paragraphs sharing one rhyme
    key has length >= P_MIN. "Longest consecutive equal-rhyme run" is a definition,
    not a swept cut.
  * The candidate reading ("spine") is the ordered written final words of that run.
  * For each candidate three matched controls are emitted: the same words REVERSED
    (headline placebo: same words, one variable = order), the paragraph INITIAL words,
    and the paragraph INTERIOR (middle) words.
  * All items are shuffled with a fixed seed and written unlabelled to packet.tsv;
    the key is kept separately in key.tsv.
"""

import sys
import os
import csv
import json
import random

P_MIN = 6        # minimum consecutive same-rhyme paragraphs (READING.md's unit of six)
RHYME_LEN = 2    # rhyme key = last two base letters of the paragraph-final word
SEED = 12345     # fixed seed; shuffles the blind packet only

# --- marks stripped when computing a rhyme key (NEVER applied to delivered text) ---
STRIP = set()
STRIP.update(range(0x064B, 0x0660))   # Arabic diacritics incl. shadda, sukun, tanwin
STRIP.update(range(0x06D6, 0x06EE))   # Quranic annotation marks
STRIP.update(range(0x0610, 0x061B))   # honorific signs
STRIP.update([0x0640,                 # tatweel
              0x0670,                 # superscript alef
              0x200C, 0x200D,         # ZWNJ / ZWJ (common in Persian)
              0xFEFF])                # BOM, defensive
# fold orthographic variants so rhyme is judged on the consonant skeleton
MAP = {
    0x0622: 0x0627, 0x0623: 0x0627, 0x0625: 0x0627, 0x0671: 0x0627,  # alef variants -> alef
    0x0649: 0x064A, 0x06CC: 0x064A,                                  # alef maqsura / farsi yeh -> yeh
    0x0629: 0x0647,                                                  # teh marbuta -> heh
    0x06A9: 0x0643,                                                  # keheh -> kaf
}


def rhyme_key(word):
    """Last RHYME_LEN base letters of a written word, marks stripped, variants folded."""
    out = []
    for ch in word:
        o = ord(ch)
        if o in STRIP:
            continue
        out.append(chr(MAP.get(o, o)))
    s = "".join(out)
    if not s:
        return ""
    return s[-RHYME_LEN:] if len(s) >= RHYME_LEN else s


def clean(tok):
    """Make a token safe for a tab/newline separated line (does not touch marks)."""
    return tok.replace("\t", " ").replace("\r", " ").replace("\n", " ")


def load_meta(raw):
    """pin -> (family, panel, lang) from records.csv; empty dict if the file is absent."""
    meta = {}
    path = os.path.join(raw, "records.csv")
    if not os.path.isfile(path):
        return meta
    with open(path, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            pin = (row.get("pin") or "").strip()
            if not pin:
                continue
            meta[pin] = ((row.get("family") or "").strip(),
                         (row.get("panel") or "?").strip() or "?",
                         (row.get("lang") or "?").strip() or "?")
    return meta


def load_paragraph_ends(raw):
    """Stream forms.tsv once.

    Returns pin -> list of (para_num, first, middle, last, rhyme_key).
    Only three words per paragraph are retained, so memory stays small.
    Blank lines and rows with no tokens are ignored, as the format note requires.
    """
    data = {}
    path = os.path.join(raw, "forms.tsv")
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n").rstrip("\r")
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            pin = parts[0]
            try:
                pnum = int(parts[1])
            except ValueError:
                continue
            toks = [t for t in parts[2:] if t != ""]
            if not toks:
                continue
            first = toks[0]
            last = toks[-1]
            mid = toks[len(toks) // 2]
            data.setdefault(pin, []).append((pnum, first, mid, last, rhyme_key(last)))
    return data


def longest_run(keys):
    """(start_index, length) of the longest run of equal, non-empty rhyme keys.

    Ties resolve to the first such run (deterministic).
    """
    best_start, best_len = 0, 0
    i, n = 0, len(keys)
    while i < n:
        if keys[i] == "":
            i += 1
            continue
        j = i + 1
        while j < n and keys[j] == keys[i]:
            j += 1
        if (j - i) > best_len:
            best_start, best_len = i, j - i
        i = j
    return best_start, best_len


def build_candidates(paragraphs, meta):
    """One candidate per qualifying record. Also return documentary counts."""
    cands = []
    n_records = 0
    n_six = 0           # records with >= P_MIN paragraphs
    for pin, paras in paragraphs.items():
        n_records += 1
        if len(paras) < P_MIN:
            continue
        n_six += 1
        paras = sorted(paras, key=lambda x: x[0])
        keys = [p[4] for p in paras]
        start, length = longest_run(keys)
        if length < P_MIN:
            continue
        run = paras[start:start + length]
        family, panel, lang = meta.get(pin, ("", "?", "?"))
        finals = [p[3] for p in run]
        cands.append({
            "pin": pin,
            "family": family,
            "panel": panel,
            "lang": lang,
            "p_start": run[0][0],
            "p_end": run[-1][0],
            "len": length,
            "rhyme": keys[start],
            "distinct_finals": len(set(finals)),
            "finals": finals,
            "firsts": [p[1] for p in run],
            "mids": [p[2] for p in run],
        })
    return cands, n_records, n_six


def make_item(cand, itype, words):
    return {
        "type": itype,
        "family": cand["family"],
        "pin": cand["pin"],
        "panel": cand["panel"],
        "lang": cand["lang"],
        "p_start": cand["p_start"],
        "p_end": cand["p_end"],
        "rhyme": cand["rhyme"],
        "len": cand["len"],
        "distinct_finals": cand["distinct_finals"],
        "text": " ".join(clean(w) for w in words),
    }


def build_items(cands):
    items = []
    for c in cands:
        items.append(make_item(c, "candidate_final", c["finals"]))
        items.append(make_item(c, "control_reversed", list(reversed(c["finals"]))))
        items.append(make_item(c, "control_initial", c["firsts"]))
        items.append(make_item(c, "control_interior", c["mids"]))
    return items


def median(values):
    if not values:
        return 0
    s = sorted(values)
    m = len(s) // 2
    if len(s) % 2:
        return s[m]
    return (s[m - 1] + s[m]) / 2


def write_outputs(out, cands, items, n_records, n_six):
    os.makedirs(out, exist_ok=True)

    rng = random.Random(SEED)
    order = list(range(len(items)))
    rng.shuffle(order)
    width = max(4, len(str(len(items))))

    # Blind packet: item_id and written text only, no labels.
    with open(os.path.join(out, "packet.tsv"), "w", encoding="utf-8") as fh:
        fh.write("item_id\ttext\n")
        for new_id, idx in enumerate(order, start=1):
            fh.write("P{:0{w}d}\t{}\n".format(new_id, items[idx]["text"], w=width))

    # Key: everything hidden from the packet, kept separate.
    with open(os.path.join(out, "key.tsv"), "w", encoding="utf-8") as fh:
        fh.write("item_id\ttype\tfamily\tpin\tpanel\tlang\tp_start\tp_end\trhyme\t"
                 "run_len\tdistinct_finals\ttext\n")
        for new_id, idx in enumerate(order, start=1):
            it = items[idx]
            fh.write("P{:0{w}d}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\n".format(
                new_id, it["type"], it["family"], it["pin"], it["panel"], it["lang"],
                it["p_start"], it["p_end"], it["rhyme"], it["len"],
                it["distinct_finals"], it["text"], w=width))

    # Candidate-only view with source coordinates, for reproduction and relocation.
    with open(os.path.join(out, "candidates.tsv"), "w", encoding="utf-8") as fh:
        fh.write("family\tpin\tpanel\tlang\tp_start\tp_end\trun_len\trhyme\t"
                 "distinct_finals\tspine\n")
        for c in sorted(cands, key=lambda x: (-x["len"], x["family"], x["pin"])):
            fh.write("{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\n".format(
                c["family"], c["pin"], c["panel"], c["lang"], c["p_start"], c["p_end"],
                c["len"], c["rhyme"], c["distinct_finals"],
                " ".join(clean(w) for w in c["finals"])))

    # Denominators and frozen settings.
    by_panel = {}
    by_lang = {}
    for c in cands:
        by_panel[c["panel"]] = by_panel.get(c["panel"], 0) + 1
        by_lang[c["lang"]] = by_lang.get(c["lang"], 0) + 1
    lengths = [c["len"] for c in cands]
    summary = {
        "parameters": {
            "P_MIN": P_MIN,
            "RHYME_LEN": RHYME_LEN,
            "SEED": SEED,
            "stripped_code_points": sorted(STRIP),
            "folded_code_points": {hex(k): hex(v) for k, v in sorted(MAP.items())},
        },
        "records_in_forms": n_records,
        "records_with_at_least_P_MIN_paragraphs": n_six,
        "qualifying_litanies": len(cands),
        "qualifying_by_panel": by_panel,
        "qualifying_by_lang": by_lang,
        "run_length_min": min(lengths) if lengths else 0,
        "run_length_median": median(lengths),
        "run_length_max": max(lengths) if lengths else 0,
        "runs_length_ge_12": sum(1 for v in lengths if v >= 12),
        "pure_refrain_runs_distinct_final_eq_1": sum(1 for c in cands if c["distinct_finals"] == 1),
        "distinct_rhyme_keys_among_candidates": len({c["rhyme"] for c in cands}),
        "packet_items": len(items),
        "items_per_candidate": 4,
        "note": ("Denominator for multiple-attempt adjustment is qualifying_litanies. "
                 "control_reversed is the headline matched placebo (same words, order "
                 "reversed). The packet is unlabelled; read blind, then open key.tsv."),
    }
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2, sort_keys=True)
    with open(os.path.join(out, "summary.txt"), "w", encoding="utf-8") as fh:
        fh.write("Rhyme-spine pilot summary\n")
        fh.write("=========================\n\n")
        fh.write("Frozen parameters: P_MIN={}, RHYME_LEN={}, SEED={}\n\n".format(
            P_MIN, RHYME_LEN, SEED))
        fh.write("records in forms.tsv ................ {}\n".format(n_records))
        fh.write("records with >= {} paragraphs ....... {}\n".format(P_MIN, n_six))
        fh.write("qualifying litanies ................. {}\n".format(len(cands)))
        fh.write("  by panel .......................... {}\n".format(
            dict(sorted(by_panel.items()))))
        fh.write("  by language ....................... {}\n".format(
            dict(sorted(by_lang.items()))))
        fh.write("run length min / median / max ....... {} / {} / {}\n".format(
            summary["run_length_min"], summary["run_length_median"],
            summary["run_length_max"]))
        fh.write("runs of length >= 12 (strongest) .... {}\n".format(
            summary["runs_length_ge_12"]))
        fh.write("pure-refrain runs (one end-word) .... {}\n".format(
            summary["pure_refrain_runs_distinct_final_eq_1"]))
        fh.write("distinct rhyme keys ................. {}\n".format(
            summary["distinct_rhyme_keys_among_candidates"]))
        fh.write("packet items (4 per candidate) ...... {}\n".format(len(items)))
    return summary


def main(argv):
    if len(argv) < 3:
        sys.stderr.write("usage: python3 -B pilot.py RAW OUT\n")
        return 2
    raw, out = argv[1], argv[2]
    meta = load_meta(raw)
    paragraphs = load_paragraph_ends(raw)
    cands, n_records, n_six = build_candidates(paragraphs, meta)
    items = build_items(cands)
    write_outputs(out, cands, items, n_records, n_six)
    sys.stderr.write(
        "rhyme-spine pilot: {} records, {} with >={} paragraphs, {} qualifying, "
        "{} packet items -> {}\n".format(
            n_records, n_six, P_MIN, len(cands), len(items), out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
