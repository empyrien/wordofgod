#!/usr/bin/env python3
# study.py -- reading a connected thought across separated response slots.
#
# Offline. Python 3.9 standard library only. No network, no subprocess, no
# imports from outside this study. Invoked by the supplied runner as:
#
#     python3 -B study.py RAW OUT
#
# RAW is a directory with records.csv, records.tsv, forms-index.tsv and
# forms.tsv in the documented formats. OUT is a directory for results.
#
# The script does NOT decide whether anything is a connected thought. It
# detects an originally attested responsorial structure (a fixed frame that
# recurs with one varying slot), extracts the ordered varying slots as a
# candidate reading, builds strictly matched controls and a fresh continuation,
# flags the cases that are already connected by contiguous attestation
# elsewhere, and writes text-free coordinates with full denominators for a
# later blind read. See protocol.md.
#
# Selection uses token identity (the forms-index integer id) and position only.
# Abjad values are never used to choose a word. No source text -- no written or
# normalized word -- is written to OUT.

import sys
import os
import json
import csv
import random
import itertools
from bisect import bisect_left
from collections import defaultdict

# ---- frozen parameters (any change must be recorded in protocol.md) -------
L = 3            # frame context length on each side of the varying slot
KMIN = 3         # minimum recurrences of a frame to count as a pattern
KMAX = 8         # cap on the number of responses used in one candidate
N_PERM = 5       # order-shuffle controls per candidate
N_MATCH = 3      # genre/structure-matched controls per candidate
SEED = 20261224  # fixed seed


def die(msg):
    sys.stderr.write("study.py: " + msg + "\n")
    sys.exit(2)


# ---- parsing --------------------------------------------------------------

def load_panels(raw):
    """pin -> (panel, lang) from records.csv. Tolerant of extra columns."""
    panels = {}
    path = os.path.join(raw, "records.csv")
    if not os.path.exists(path):
        return panels
    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                pin = (row.get("pin") or "").strip()
                if not pin:
                    continue
                panels[pin] = ((row.get("panel") or "-").strip() or "-",
                               (row.get("lang") or "-").strip() or "-")
    except Exception as exc:  # malformed csv should not be fatal
        sys.stderr.write("study.py: records.csv not fully read: %r\n" % exc)
    return panels


def parse_record_line(line):
    """Parse one records.tsv line.

    Layout (space delimited, no header):
        pin family lang split n ending1 ... endingN totalTokens id1 ... idT

    Returns (pin, lang, endings, ids) or ("skip", pin_or_None).
    """
    tok = line.split()
    if len(tok) < 6:
        return ("skip", None)
    pin = tok[0]
    lang = tok[2]
    try:
        n = int(tok[4])
    except ValueError:
        return ("skip", pin)
    base = 5
    if n < 1 or len(tok) < base + n + 1:
        return ("skip", pin)
    try:
        endings = [int(x) for x in tok[base:base + n]]
        total = int(tok[base + n])
    except ValueError:
        return ("skip", pin)
    id_start = base + n + 1
    ids_raw = tok[id_start:id_start + total]
    if len(ids_raw) != total or total < 1:
        return ("skip", pin)
    try:
        ids = [int(x) for x in ids_raw]
    except ValueError:
        return ("skip", pin)
    # endingN should equal totalTokens; if not, the coordinate map is unsafe.
    if not endings or endings[-1] != total:
        return ("skip", pin)
    return (pin, lang, endings, ids)


def iter_records(raw):
    path = os.path.join(raw, "records.tsv")
    if not os.path.exists(path):
        die("RAW/records.tsv not found")
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            yield parse_record_line(line)


def pos_to_coord(g, endings):
    """1-based global position g within a record -> (paragraph, word), 1-based."""
    p = bisect_left(endings, g)
    if p >= len(endings):
        p = len(endings) - 1
    prev = endings[p - 1] if p > 0 else 0
    return (p + 1, g - prev)


# ---- detection ------------------------------------------------------------

def detect_patterns(ids):
    """Return list of selected slot-index lists (0-based) for this record."""
    n = len(ids)
    if n < 2 * L + 1:
        return []
    groups = defaultdict(list)
    for i in range(L, n - L):
        left = tuple(ids[i - L:i])
        right = tuple(ids[i + 1:i + 1 + L])
        groups[(left, right)].append(i)
    out = []
    span = 2 * L + 1
    for positions in groups.values():
        if len(positions) < KMIN:
            continue
        # greedily keep disjoint windows in textual order
        sel = []
        last = None
        for i in positions:  # already ascending
            if last is None or i - last >= span:
                sel.append(i)
                last = i
        if len(sel) >= KMIN:
            out.append(sel)
    return out


def make_perms(m, rng):
    ident = tuple(range(m))
    perms = []
    if m <= 6:
        allp = [p for p in itertools.permutations(range(m)) if p != ident]
        rng.shuffle(allp)
        perms = allp[:N_PERM]
    else:
        seen = set()
        tries = 0
        while len(seen) < N_PERM and tries < N_PERM * 40:
            p = list(range(m))
            rng.shuffle(p)
            p = tuple(p)
            if p != ident and p not in seen:
                seen.add(p)
                perms.append(p)
            tries += 1
    return perms


# ---- main -----------------------------------------------------------------

def main():
    if len(sys.argv) < 3:
        die("usage: python3 -B study.py RAW OUT")
    raw = sys.argv[1]
    out = sys.argv[2]
    if not os.path.isdir(raw):
        die("RAW is not a directory: %s" % raw)
    os.makedirs(out, exist_ok=True)
    rng = random.Random(SEED)

    panels = load_panels(raw)

    records_total = 0
    records_parsed = 0
    records_skipped = 0
    tokens_total = 0

    candidates = []  # list of dicts

    # ---- pass 1: detect candidates -----------------------------------
    for rec in iter_records(raw):
        records_total += 1
        if rec[0] == "skip":
            records_skipped += 1
            continue
        pin, lang, endings, ids = rec
        records_parsed += 1
        tokens_total += len(ids)
        panel, clang = panels.get(pin, ("-", lang or "-"))
        if clang == "-" and lang:
            clang = lang
        for sel in detect_patterns(ids):
            m = min(len(sel), KMAX)
            if m < KMIN:
                continue
            cand_i = sel[:m]
            cont_i = sel[m:2 * m] if len(sel) >= 2 * m else None
            cand = {
                "pin": pin,
                "panel": panel,
                "lang": clang,
                "L": L,
                "m": m,
                "slot_ids": tuple(ids[i] for i in cand_i),
                "slot_coords": [pos_to_coord(i + 1, endings) for i in cand_i],
                "frame_first": cand_i[0] + 1,
                "frame_last": cand_i[-1] + 1,
                "cont_coords": ([pos_to_coord(i + 1, endings) for i in cont_i]
                                if cont_i else None),
                "contig_other": 0,
                "contig_same": 0,
            }
            candidates.append(cand)

    for idx, c in enumerate(candidates):
        c["id"] = "C%06d" % idx

    # ---- pass 2: contiguous-attestation (validation) -----------------
    # A candidate is "already answered" if its ordered slot words occur as a
    # contiguous run in another record. Guarded: a failure records a skip and
    # leaves the counts at zero rather than aborting the run.
    attestation_ok = True
    if candidates:
        try:
            sig_by_len = defaultdict(lambda: defaultdict(list))
            home_pin = {}
            for c in candidates:
                sig_by_len[c["m"]][c["slot_ids"]].append(c["id"])
                home_pin[c["id"]] = c["pin"]
            lengths = sorted(sig_by_len.keys())
            by_id = {c["id"]: c for c in candidates}
            for rec in iter_records(raw):
                if rec[0] == "skip":
                    continue
                pin, lang, endings, ids = rec
                n = len(ids)
                for ln in lengths:
                    d = sig_by_len[ln]
                    if not d:
                        continue
                    for j in range(0, n - ln + 1):
                        key = tuple(ids[j:j + ln])
                        hit = d.get(key)
                        if hit is None:
                            continue
                        for cid in hit:
                            if home_pin[cid] != pin:
                                by_id[cid]["contig_other"] += 1
                            else:
                                by_id[cid]["contig_same"] += 1
        except Exception as exc:
            attestation_ok = False
            sys.stderr.write("study.py: attestation pass skipped: %r\n" % exc)

    # ---- build controls and the blinded packet -----------------------
    by_group = defaultdict(list)
    for c in candidates:
        by_group[(c["panel"], c["lang"], c["m"])].append(c["id"])
    by_id = {c["id"]: c for c in candidates}

    order_controls_total = 0
    matched_requested = 0
    matched_provided = 0
    continuations_available = 0
    continuations_unavailable = 0

    controls = []       # unblinded control detail
    packet_items = []   # (type, parent_id, coords)

    for c in candidates:
        cid = c["id"]
        packet_items.append(("candidate", cid, c["slot_coords"]))

        # order shuffles of the same words
        for k, perm in enumerate(make_perms(c["m"], rng)):
            coords = [c["slot_coords"][p] for p in perm]
            ctrl_id = "%s-o%d" % (cid, k)
            controls.append({"id": ctrl_id, "parent": cid,
                             "type": "order", "coords": coords})
            packet_items.append(("order", cid, coords))
            order_controls_total += 1

        # genre/structure-matched controls from comparable material
        pool = [x for x in by_group[(c["panel"], c["lang"], c["m"])]
                if x != cid and by_id[x]["pin"] != c["pin"]]
        matched_requested += N_MATCH
        if pool:
            chosen = rng.sample(pool, min(N_MATCH, len(pool)))
            for k, src in enumerate(chosen):
                coords = by_id[src]["slot_coords"]
                ctrl_id = "%s-m%d" % (cid, k)
                controls.append({"id": ctrl_id, "parent": cid,
                                 "type": "matched", "source": src,
                                 "coords": coords})
                packet_items.append(("matched", cid, coords))
                matched_provided += 1

        # fresh continuation
        if c["cont_coords"]:
            ctrl_id = "%s-k" % cid
            controls.append({"id": ctrl_id, "parent": cid,
                             "type": "continuation", "coords": c["cont_coords"]})
            packet_items.append(("continuation", cid, c["cont_coords"]))
            continuations_available += 1
        else:
            continuations_unavailable += 1

    matched_shortfall = matched_requested - matched_provided

    # blind the packet: randomize order, assign ids, withhold type
    rng.shuffle(packet_items)

    # ---- write outputs (text-free) -----------------------------------
    with open(os.path.join(out, "candidates.jsonl"), "w", encoding="utf-8") as f:
        for c in candidates:
            f.write(json.dumps({
                "id": c["id"], "pin": c["pin"], "panel": c["panel"],
                "lang": c["lang"], "L": c["L"], "m": c["m"],
                "slot_coords": c["slot_coords"],
                "frame_first": c["frame_first"], "frame_last": c["frame_last"],
                "continuation_available": bool(c["cont_coords"]),
                "contig_attest_other_record": c["contig_other"],
                "contig_attest_same_record": c["contig_same"],
                "answered_case": bool(c["contig_other"] > 0),
            }, ensure_ascii=True) + "\n")

    with open(os.path.join(out, "controls.jsonl"), "w", encoding="utf-8") as f:
        for ct in controls:
            f.write(json.dumps(ct, ensure_ascii=True) + "\n")

    with open(os.path.join(out, "packet.jsonl"), "w", encoding="utf-8") as f, \
         open(os.path.join(out, "key.jsonl"), "w", encoding="utf-8") as kf:
        for n, (typ, parent, coords) in enumerate(packet_items):
            item_id = "I%06d" % n
            f.write(json.dumps({"item": item_id, "coords": coords},
                               ensure_ascii=True) + "\n")
            kf.write(json.dumps({"item": item_id, "type": typ,
                                 "parent": parent}, ensure_ascii=True) + "\n")

    # denominators
    answered = sum(1 for c in candidates if c["contig_other"] > 0)
    by_panel = defaultdict(int)
    by_lang = defaultdict(int)
    by_len = defaultdict(int)
    for c in candidates:
        by_panel[c["panel"]] += 1
        by_lang[c["lang"]] += 1
        by_len[c["m"]] += 1

    summary = {
        "parameters": {"L": L, "KMIN": KMIN, "KMAX": KMAX,
                       "N_PERM": N_PERM, "N_MATCH": N_MATCH, "SEED": SEED},
        "records_total": records_total,
        "records_parsed": records_parsed,
        "records_skipped": records_skipped,
        "tokens_total": tokens_total,
        "candidates_total": len(candidates),
        "candidates_by_panel": dict(by_panel),
        "candidates_by_lang": dict(by_lang),
        "candidates_by_length": {str(k): v for k, v in sorted(by_len.items())},
        "answered_cases_contig_other_record": answered,
        "discovery_cases_zero_attestation": len(candidates) - answered,
        "attestation_pass_completed": attestation_ok,
        "order_controls_total": order_controls_total,
        "matched_controls_requested": matched_requested,
        "matched_controls_provided": matched_provided,
        "matched_controls_shortfall": matched_shortfall,
        "continuations_available": continuations_available,
        "continuations_unavailable": continuations_unavailable,
        "packet_items_total": len(packet_items),
        "external_answered_key_present": os.path.exists(
            os.path.join(raw, "answered.csv")),
    }
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=True, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
