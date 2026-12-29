#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A hidden thread inside one litany: the two-sided one-word slot.

Usage:
    python3 -B test.py RAW OUT

RAW  : directory containing records.csv, records.tsv, forms.tsv, forms-index.tsv
OUT  : fresh output directory (created if absent)

The program searches each single BH/BB main work for a recurring template
"L X R", where the written material L and R is identical across many occurrences
and the single token X changes.  The ordered sequence of changing tokens is the
"thread".  It is scored with a bigram model learned only from 'Abdu'l-Baha, the
best thread per work is selected, matched controls are built from the same work,
and a blinded reading packet is written to OUT.

No network, no subprocess, standard library only (Python 3.9).  The program does
not use its own file name, so it runs identically if invoked as study.py.

This script performs no linguistic judgement and asserts no result; it only
prepares material for blinded readers.
"""

import sys
import os
import csv
import json
import math
import bisect
import hashlib
from collections import defaultdict

# --------------------------------------------------------------------------- #
# Frozen parameters (pre-registered in protocol.md; not swept).
# --------------------------------------------------------------------------- #
ALLOWED_SPLITS = {"0", "1", "2", "3"}      # split 4 excluded (prior experiment)
CAND_PANELS = {"BH", "BB"}
SCORE_PANEL = "AB"
CAND_LANGS = {"ar", "fa"}
K_MIN = 8                 # minimum frame occurrences to qualify
OPEN = 8                  # opening length shown to readers
CONT = 6                  # withheld continuation length
TIER_A = 14               # k >= TIER_A yields a full 6-word continuation
ALPHA = 1.0               # add-one smoothing for the bigram scorer
R_TRIALS = 999            # permutations for the order diagnostic
CAP = 40                  # maximum candidates presented
FLOOR = 24                # desired minimum (not forced)
RESERVE = 50              # extra candidates carried into surface validation


def sha_int(s):
    return int(hashlib.sha256(s.encode("utf-8")).hexdigest(), 16)


def hash_order(n, ns):
    """Indices 0..n-1 ordered by SHA-256 of 'ns/i'."""
    return sorted(range(n), key=lambda i: hashlib.sha256(
        ("%s/%d" % (ns, i)).encode("utf-8")).hexdigest())


def permute_by_hash(seq, ns, trial):
    """Reorder seq by SHA-256 of 'ns/trial/i'."""
    n = len(seq)
    order = sorted(range(n), key=lambda i: hashlib.sha256(
        ("%s/%d/%d" % (ns, trial, i)).encode("utf-8")).hexdigest())
    return [seq[i] for i in order]


# --------------------------------------------------------------------------- #
# Metadata
# --------------------------------------------------------------------------- #
def load_meta(raw):
    """pin -> dict(panel, lang, split) from records.csv."""
    meta = {}
    path = os.path.join(raw, "records.csv")
    with open(path, "r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            pin = (row.get("pin") or "").strip()
            if not pin:
                continue
            meta[pin] = {
                "panel": (row.get("panel") or "").strip(),
                "lang": (row.get("lang") or "").strip(),
                "split": (row.get("split") or "").strip(),
            }
    return meta


# --------------------------------------------------------------------------- #
# records.tsv parsing
# --------------------------------------------------------------------------- #
def parse_records_line(line):
    """
    Return (pin, family, lang, split, endings, ids) or None if malformed.
    The caller decides whether to keep only main records (pin == family).
    Layout: pin family lang split n ending1..endingN totalTokens id1..idT
    """
    f = line.split()
    if len(f) < 6:
        return None
    pin, family, lang, split = f[0], f[1], f[2], f[3]
    try:
        n = int(f[4])
    except ValueError:
        return None
    if n < 1 or len(f) < 5 + n + 1:
        return None
    try:
        endings = [int(x) for x in f[5:5 + n]]
        total = int(f[5 + n])
    except ValueError:
        return None
    ids_str = f[5 + n + 1:5 + n + 1 + total]
    if len(ids_str) != total or total < 3:
        return None
    if endings[-1] != total:
        return None
    try:
        ids = [int(x) for x in ids_str]
    except ValueError:
        return None
    return pin, family, lang, split, endings, ids


def starts_of(endings):
    return [0] + endings[:-1]


def pos_to_coord(starts, ends, s):
    """0-based stream index s -> (paragraph_number_1based, word_number_1based)."""
    p = bisect.bisect_right(ends, s)
    return p + 1, s - starts[p] + 1


# --------------------------------------------------------------------------- #
# Pass A: bigram language models from 'Abdu'l-Baha prose
# --------------------------------------------------------------------------- #
def build_models(raw, meta):
    uni = {"ar": defaultdict(int), "fa": defaultdict(int)}
    big = {"ar": defaultdict(lambda: defaultdict(int)),
           "fa": defaultdict(lambda: defaultdict(int))}
    n_rec = {"ar": 0, "fa": 0}
    with open(os.path.join(raw, "records.tsv"), "r", encoding="utf-8") as fh:
        for line in fh:
            parsed = parse_records_line(line)
            if parsed is None:
                continue
            pin, family, lang, split, endings, ids = parsed
            if pin != family:
                continue
            m = meta.get(pin)
            if m is None or m["panel"] != SCORE_PANEL:
                continue
            if split not in ALLOWED_SPLITS or lang not in ("ar", "fa"):
                continue
            n_rec[lang] += 1
            u, b = uni[lang], big[lang]
            starts = starts_of(endings)
            # count bigrams within paragraphs only
            for p in range(len(endings)):
                a, z = starts[p], endings[p]
                for s in range(a, z):
                    u[ids[s]] += 1
                for s in range(a, z - 1):
                    b[ids[s]][ids[s + 1]] += 1
    models = {}
    for lang in ("ar", "fa"):
        v = len(uni[lang])
        models[lang] = (dict(uni[lang]),
                        {w: dict(d) for w, d in big[lang].items()},
                        v, n_rec[lang])
    return models


def score_seq(ids, model):
    """Mean log2 P(w2|w1) over adjacent pairs; -inf if fewer than 2 tokens."""
    if ids is None or len(ids) < 2:
        return float("-inf")
    uni, big, v, _ = model
    if v == 0:
        return float("-inf")
    total = 0.0
    for i in range(len(ids) - 1):
        w1, w2 = ids[i], ids[i + 1]
        c1 = uni.get(w1, 0)
        c12 = big.get(w1, {}).get(w2, 0)
        p = (c12 + ALPHA) / (c1 + ALPHA * v)
        total += math.log2(p)
    return total / (len(ids) - 1)


# --------------------------------------------------------------------------- #
# Frame detection within one work
# --------------------------------------------------------------------------- #
def detect_frames(ids):
    """
    Group interior positions by (left, right) = (ids[i-1], ids[i+1]) around a
    slot at i.  Return a list of qualifying frames (k >= K_MIN, >= 2 distinct
    slot tokens), each a dict with slot stream-indices, fillers and maximal
    signature.
    """
    t = len(ids)
    groups = defaultdict(list)          # (left,right) -> [slot index s]
    for s in range(1, t - 1):
        groups[(ids[s - 1], ids[s + 1])].append(s)
    frames = []
    for (left, right), slots in groups.items():
        if len(slots) < K_MIN:
            continue
        fillers = [ids[s] for s in slots]
        if len(set(fillers)) < 2:
            continue
        # maximal extension outward from the slot; offsets +-1 are the known
        # (left, right) neighbours, so extension begins at offset 2.
        lext = []
        d = 2
        while True:
            lo = slots[0] - d
            if lo < 0:
                break
            tok = ids[lo]
            ok = all((s - d) >= 0 and ids[s - d] == tok for s in slots)
            if not ok:
                break
            lext.append(tok)   # tokens at slot-2, slot-3, ... (outward)
            d += 1
        rext = []
        d = 2
        while True:
            hi = slots[0] + d
            if hi >= t:
                break
            tok = ids[hi]
            ok = all((s + d) < t and ids[s + d] == tok for s in slots)
            if not ok:
                break
            rext.append(tok)   # tokens at slot+2, slot+3, ... (outward)
            d += 1
        sig_left = tuple(reversed(lext)) + (left,)
        sig_right = (right,) + tuple(rext)
        frames.append({
            "slots": slots,
            "fillers": fillers,
            "k": len(slots),
            "sig": (sig_left, sig_right),
        })
    return frames


def choose_plain(endings, pin):
    """Pick a within-paragraph intact span of length OPEN (+ up to CONT)."""
    starts = starts_of(endings)
    paras = list(range(len(endings)))
    # prefer paragraphs long enough for opening + continuation
    long_ok = [p for p in paras if endings[p] - starts[p] >= OPEN + CONT]
    short_ok = [p for p in paras if endings[p] - starts[p] >= OPEN]
    pool = long_ok if long_ok else short_ok
    if not pool:
        return None
    pool.sort(key=lambda p: hashlib.sha256(
        ("within-plain-para-v1/%s/%d" % (pin, p)).encode("utf-8")).hexdigest())
    p = pool[0]
    plen = endings[p] - starts[p]
    room = plen - OPEN
    st_local = sha_int("within-plain-start-v1/%s/%d" % (pin, p)) % (room + 1)
    g = starts[p] + st_local
    open_slots = list(range(g, g + OPEN))
    cont_room = plen - (st_local + OPEN)
    cont_slots = list(range(g + OPEN, g + OPEN + min(CONT, max(0, cont_room))))
    return {"open_slots": open_slots, "cont_slots": cont_slots}


def build_bundle(pin, lang, endings, ids, model):
    frames = detect_frames(ids)
    if not frames:
        return None
    for fr in frames:
        fr["open_ids"] = fr["fillers"][:OPEN]
        fr["score"] = score_seq(fr["open_ids"], model)
    frames.sort(key=lambda fr: (-fr["score"], fr["sig"][0], fr["sig"][1]))
    cand = frames[0]
    matched = None
    for fr in frames[1:]:
        if fr["sig"] != cand["sig"]:
            matched = fr
            break
    # matched: closest k to candidate among the rest with distinct signature
    if matched is not None:
        rest = [fr for fr in frames[1:] if fr["sig"] != cand["sig"]]
        rest.sort(key=lambda fr: (abs(fr["k"] - cand["k"]), -fr["k"]))
        matched = rest[0]

    def pack(fr):
        return {
            "k": fr["k"],
            "sig_left": list(fr["sig"][0]),
            "sig_right": list(fr["sig"][1]),
            "open_slots": fr["slots"][:OPEN],
            "cont_slots": fr["slots"][OPEN:OPEN + CONT],
            "open_ids": fr["fillers"][:OPEN],
            "cont_ids": fr["fillers"][OPEN:OPEN + CONT],
            "score": fr["score"],
        }

    bundle = {
        "pin": pin,
        "lang": lang,
        "endings": endings,
        "cand": pack(cand),
        "matched": pack(matched) if matched is not None else None,
        "plain": choose_plain(endings, pin),
    }
    if bundle["plain"] is not None:
        starts = starts_of(endings)

        def ids_of(slots):
            return [ids[s] for s in slots]
        bundle["plain"]["open_ids"] = ids_of(bundle["plain"]["open_slots"])
        bundle["plain"]["cont_ids"] = ids_of(bundle["plain"]["cont_slots"])
        bundle["plain"]["score"] = score_seq(
            bundle["plain"]["open_ids"], model)
    return bundle


# --------------------------------------------------------------------------- #
# Pass B: scan candidate works
# --------------------------------------------------------------------------- #
def scan_candidates(raw, meta, models, stats):
    bundles = []
    with open(os.path.join(raw, "records.tsv"), "r", encoding="utf-8") as fh:
        for line in fh:
            parsed = parse_records_line(line)
            if parsed is None:
                stats["malformed"] += 1
                continue
            pin, family, lang, split, endings, ids = parsed
            if pin != family:
                continue
            m = meta.get(pin)
            if m is None or m["panel"] not in CAND_PANELS:
                continue
            if split not in ALLOWED_SPLITS:
                continue
            if lang not in CAND_LANGS:
                stats["skipped_lang"] += 1
                continue
            model = models.get(lang)
            if model is None or model[2] == 0:
                stats["skipped_nomodel"] += 1
                continue
            stats["works_scanned"] += 1
            bundle = build_bundle(pin, lang, endings, ids, model)
            if bundle is not None:
                stats["works_with_frames"] += 1
                bundles.append(bundle)
    return bundles


# --------------------------------------------------------------------------- #
# Order diagnostic
# --------------------------------------------------------------------------- #
def order_rank(open_ids, model, cand_id):
    obs = score_seq(open_ids, model)
    if obs == float("-inf"):
        return 1000
    ge = 0
    ns = "within-opening-shuffle-v1/%s" % cand_id
    for j in range(1, R_TRIALS + 1):
        perm = permute_by_hash(open_ids, ns, j)
        if score_seq(perm, model) >= obs:
            ge += 1
    return 1 + ge


# --------------------------------------------------------------------------- #
# Pass C: surfaces for selected works
# --------------------------------------------------------------------------- #
def load_surfaces(raw, pins):
    surf = {p: {} for p in pins}
    if not pins:
        return surf
    with open(os.path.join(raw, "forms.tsv"), "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            f = line.split("\t")
            if len(f) < 3:
                continue
            pin = f[0]
            if pin not in surf:
                continue
            try:
                para = int(f[1])
            except ValueError:
                continue
            toks = [t for t in f[2:] if t != ""]
            if not toks:
                continue
            surf[pin][para] = toks
    return surf


def surfaces_valid(pin, endings, surf):
    starts = starts_of(endings)
    tbl = surf.get(pin, {})
    for p in range(len(endings)):
        expected = endings[p] - starts[p]
        if expected == 0:          # empty paragraph: forms.tsv omits the row
            continue
        if (p + 1) not in tbl:
            return False
        if len(tbl[p + 1]) != expected:
            return False
    return True


def surface_tokens(pin, endings, surf, slots):
    starts = starts_of(endings)
    ends = endings
    out = []
    tbl = surf[pin]
    for s in slots:
        p = bisect.bisect_right(ends, s)
        out.append(tbl[p + 1][s - starts[p]])
    return out


# --------------------------------------------------------------------------- #
# Assemble packet
# --------------------------------------------------------------------------- #
def assemble(selected, surf, models):
    cards = []          # list of dicts, pre-shuffle
    for cand in selected:
        pin = cand["pin"]
        lang = cand["lang"]
        endings = cand["endings"]
        starts = starts_of(endings)
        ends = endings
        cid = cand["id"]

        def coords(slots):
            return [list(pos_to_coord(starts, ends, s)) for s in slots]

        def surf_of(slots):
            return surface_tokens(pin, endings, surf, slots)

        # kept
        k_open = cand["cand"]["open_slots"]
        k_cont = cand["cand"]["cont_slots"]
        cards.append({
            "cand_id": cid, "arm": "kept", "pin": pin,
            "open_surf": surf_of(k_open), "open_coord": coords(k_open),
            "cont_surf": surf_of(k_cont), "cont_coord": coords(k_cont),
            "open_ids": cand["cand"]["open_ids"],
            "cont_ids": cand["cand"]["cont_ids"],
        })
        # shuffle: same words, reordered
        so = hash_order(len(k_open), "within-cardshuffle-v1/%s" % cid)
        sc = hash_order(len(k_cont), "within-cardshuffle-cont-v1/%s" % cid)
        ks_open_surf = surf_of(k_open)
        ks_cont_surf = surf_of(k_cont)
        cards.append({
            "cand_id": cid, "arm": "shuffle", "pin": pin,
            "open_surf": [ks_open_surf[i] for i in so],
            "open_coord": [coords(k_open)[i] for i in so],
            "cont_surf": [ks_cont_surf[i] for i in sc],
            "cont_coord": [coords(k_cont)[i] for i in sc],
            "open_ids": [cand["cand"]["open_ids"][i] for i in so],
            "cont_ids": [cand["cand"]["cont_ids"][i] for i in sc],
        })
        # matched (same work), if present
        if cand["matched"] is not None:
            mo = cand["matched"]["open_slots"]
            mc = cand["matched"]["cont_slots"]
            cards.append({
                "cand_id": cid, "arm": "matched", "pin": pin,
                "open_surf": surf_of(mo), "open_coord": coords(mo),
                "cont_surf": surf_of(mc), "cont_coord": coords(mc),
                "open_ids": cand["matched"]["open_ids"],
                "cont_ids": cand["matched"]["cont_ids"],
            })
        # plain (same work), if present
        if cand["plain"] is not None:
            po = cand["plain"]["open_slots"]
            pc = cand["plain"]["cont_slots"]
            cards.append({
                "cand_id": cid, "arm": "plain", "pin": pin,
                "open_surf": surf_of(po), "open_coord": coords(po),
                "cont_surf": surf_of(pc), "cont_coord": coords(pc),
                "open_ids": cand["plain"]["open_ids"],
                "cont_ids": cand["plain"]["cont_ids"],
            })

    # global deterministic shuffle of cards
    for c in cards:
        c["uid"] = "%s/%s" % (c["cand_id"], c["arm"])
    cards.sort(key=lambda c: hashlib.sha256(
        ("within-cards-order-v1/%s" % c["uid"]).encode("utf-8")).hexdigest())
    for i, c in enumerate(cards, 1):
        c["num"] = i
    return cards


def write_outputs(out, selected, cards, stats, models):
    os.makedirs(out, exist_ok=True)

    # cards.txt (blind packet: original script openings only)
    with open(os.path.join(out, "cards.txt"), "w", encoding="utf-8") as fh:
        fh.write("# numbered cards, original script, opening tokens only\n")
        for c in cards:
            fh.write("%d\t%s\n" % (c["num"], " ".join(c["open_surf"])))

    # continuation.txt (withheld)
    with open(os.path.join(out, "continuation.txt"), "w",
              encoding="utf-8") as fh:
        fh.write("# withheld continuations, same card numbers\n")
        for c in cards:
            if c["cont_surf"]:
                fh.write("%d\t%s\n" % (c["num"], " ".join(c["cont_surf"])))

    # coordinates.csv (positions only, no text)
    with open(os.path.join(out, "coordinates.csv"), "w", encoding="utf-8",
              newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["card", "arm", "section", "pin", "paragraph", "word"])
        for c in cards:
            for coord in c["open_coord"]:
                w.writerow([c["num"], c["arm"], "opening", c["pin"],
                            coord[0], coord[1]])
            for coord in c["cont_coord"]:
                w.writerow([c["num"], c["arm"], "continuation", c["pin"],
                            coord[0], coord[1]])

    # key.json (private)
    key = {"cards": []}
    for c in cards:
        key["cards"].append({
            "card": c["num"],
            "arm": c["arm"],
            "candidate": c["cand_id"],
            "pin": c["pin"],
            "opening_ids": c["open_ids"],
            "continuation_ids": c["cont_ids"],
            "opening_coord": c["open_coord"],
            "continuation_coord": c["cont_coord"],
        })
    key["candidates"] = []
    for cand in selected:
        key["candidates"].append({
            "id": cand["id"],
            "pin": cand["pin"],
            "lang": cand["lang"],
            "frame_signature": {
                "left_ids": cand["cand"]["sig_left"],
                "right_ids": cand["cand"]["sig_right"],
            },
            "k": cand["cand"]["k"],
            "opening_score": cand["cand"]["score"],
            "order_rank_out_of_1000": cand["order_rank"],
            "matched_present": cand["matched"] is not None,
            "plain_present": cand["plain"] is not None,
        })
    with open(os.path.join(out, "key.json"), "w", encoding="utf-8") as fh:
        json.dump(key, fh, ensure_ascii=True, indent=1)

    # summary.json (no words, no ids)
    cand_rows = []
    for cand in selected:
        k = cand["cand"]["k"]
        cont_len = len(cand["cand"]["cont_ids"])
        cand_rows.append({
            "id": cand["id"],
            "pin": cand["pin"],
            "lang": cand["lang"],
            "tier": "A" if k >= TIER_A else "B",
            "k": k,
            "opening_score": round(cand["cand"]["score"], 6),
            "order_rank_out_of_1000": cand["order_rank"],
            "continuation_len": cont_len,
            "matched_present": cand["matched"] is not None,
            "plain_present": cand["plain"] is not None,
        })
    summary = {
        "experiment": "two-sided one-word slot within a single work",
        "parameters": {
            "allowed_splits": sorted(ALLOWED_SPLITS),
            "candidate_panels": sorted(CAND_PANELS),
            "score_panel": SCORE_PANEL,
            "candidate_langs": sorted(CAND_LANGS),
            "k_min": K_MIN, "opening": OPEN, "continuation": CONT,
            "tier_a_threshold": TIER_A, "order_trials": R_TRIALS,
            "smoothing_alpha": ALPHA, "cap": CAP, "floor": FLOOR,
            "abjad_used": False,
        },
        "scorer": {
            "ar_records": models["ar"][3], "ar_vocab": models["ar"][2],
            "fa_records": models["fa"][3], "fa_vocab": models["fa"][2],
        },
        "corpus": stats,
        "selection": {
            "selected": len(selected),
            "met_floor": len(selected) >= FLOOR,
            "cards": len(cards),
        },
        "candidates": cand_rows,
        "notes": [
            "Positions only elsewhere; this file contains no words and no ids.",
            "order_rank is a diagnostic, not a gate; the live test is blinded reading.",
            "If selected < floor, no threshold was relaxed to reach the floor.",
        ],
    }
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=True, indent=1)


# --------------------------------------------------------------------------- #
def main():
    if len(sys.argv) != 3:
        sys.stderr.write("usage: python3 -B test.py RAW OUT\n")
        return 2
    raw, out = sys.argv[1], sys.argv[2]
    for name in ("records.csv", "records.tsv", "forms.tsv"):
        if not os.path.isfile(os.path.join(raw, name)):
            sys.stderr.write("missing input: %s\n" % name)
            return 2

    meta = load_meta(raw)
    models = build_models(raw, meta)

    stats = {
        "malformed": 0, "skipped_lang": 0, "skipped_nomodel": 0,
        "works_scanned": 0, "works_with_frames": 0,
        "surface_mismatch_dropped": 0, "signature_dedup_dropped": 0,
    }
    bundles = scan_candidates(raw, meta, models, stats)

    # rank by opening score, dedup by signature, one per work (already one)
    bundles.sort(key=lambda b: (-b["cand"]["score"], b["pin"]))
    seen_sig = set()
    ranked = []
    for b in bundles:
        sig = (tuple(b["cand"]["sig_left"]), tuple(b["cand"]["sig_right"]))
        if sig in seen_sig:
            stats["signature_dedup_dropped"] += 1
            continue
        seen_sig.add(sig)
        ranked.append(b)

    reserve = ranked[:RESERVE]

    # surfaces for the reserve, validate, keep up to CAP
    pins = {b["pin"] for b in reserve}
    surf = load_surfaces(raw, pins)
    selected = []
    for b in reserve:
        if not surfaces_valid(b["pin"], b["endings"], surf):
            stats["surface_mismatch_dropped"] += 1
            continue
        selected.append(b)
        if len(selected) >= CAP:
            break

    # assign ids and order diagnostic
    for i, b in enumerate(selected, 1):
        b["id"] = "C%03d" % i
        b["order_rank"] = order_rank(
            b["cand"]["open_ids"], models[b["lang"]], b["id"])

    cards = assemble(selected, surf, models)
    write_outputs(out, selected, cards, stats, models)
    sys.stderr.write(
        "selected %d candidate(s); %d card(s) written to %s\n"
        % (len(selected), len(cards), out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
