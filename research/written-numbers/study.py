#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
study.py  --  "Does the author's own written number choose the reading,
               read as a number?"  (phase one; see plan.md)

Usage (supplied runner):   python3 -B study.py RAW OUT

RAW is a directory containing:
  records.csv       header: pin,family,panel,lang,split,words,paragraphs,unknown
  forms.tsv         no header: pin \t paragraph_number \t word \t word ...
  forms-index.tsv   no header: integer_id \t abjad_value \t normalized_word
  records.tsv       space delimited, no header:
                    pin family lang split n ending1 ... endingN totalTokens id1 ... idT

OUT is created fresh and receives:
  summary.json       counts only, no passage text
  method.json        frozen cardinal lexicon + parameters
  cards_deckA.json   shuffled numbered original-script cards, words only
  cards_deckB.json   second deck (same-word variants kept apart)
  continuation.json  withheld second reading per card_id
  key.json           PRIVATE: card_id -> arm/is_control/source pin/deck
  coordinates.json   PRIVATE audit, no text: offsets, step values, tape positions

Standard library only. No network, no subprocess. Deterministic.

Nothing here is interpreted or scored for meaning; this program only locates
words and lays out blinded decks. The reading is done later, by the assessors.
"""

import sys
import os
import csv
import json
import hashlib
import unicodedata
from pathlib import Path

RULE_VERSION = "units-facevalue-v1"

# ---------------------------------------------------------------------------
# Frozen parameters (see plan.md).  Thresholds tried strictest-first.
# ---------------------------------------------------------------------------
THRESHOLDS = [(8, 6), (6, 3)]   # (OPEN, CONT) register standard, then relaxed
MIN_CANDIDATES = 5              # field the strictest threshold reaching this
MAX_CANDIDATES = 7              # cap so cards stay within the 24-40 budget
N_PLANTS = 4                    # sensitivity plants (ordinary prose)
LANGS = ("ar", "fa")

# Cardinal lexicon.  Keys are canonical spellings; both are normalized by norm()
# at load so matching happens in the normalized space of forms-index.tsv.
# Compounds are intentionally NOT represented: each single token is its own step.
CARDINALS_RAW = {
    # --- Arabic ones ---
    "واحد": 1, "أحد": 1, "احد": 1, "واحدة": 1, "إحدى": 1, "احدى": 1,
    "اثنان": 2, "اثنين": 2, "اثنتان": 2, "اثنتين": 2, "ثنتان": 2, "ثنتين": 2,
    "ثلاث": 3, "ثلاثة": 3, "أربع": 4, "اربع": 4, "أربعة": 4, "اربعة": 4,
    "خمس": 5, "خمسة": 5, "ست": 6, "ستة": 6, "سبع": 7, "سبعة": 7,
    "ثمان": 8, "ثماني": 8, "ثمانية": 8, "تسع": 9, "تسعة": 9,
    "عشر": 10, "عشرة": 10,
    # --- Arabic tens ---
    "عشرون": 20, "عشرين": 20, "ثلاثون": 30, "ثلاثين": 30,
    "أربعون": 40, "اربعون": 40, "أربعين": 40, "اربعين": 40,
    "خمسون": 50, "خمسين": 50, "ستون": 60, "ستين": 60,
    "سبعون": 70, "سبعين": 70, "ثمانون": 80, "ثمانين": 80,
    "تسعون": 90, "تسعين": 90,
    # --- Arabic hundreds / thousand ---
    "مائة": 100, "مئة": 100, "ماءة": 100, "مائتان": 200, "مائتين": 200,
    "مئتان": 200, "مئتين": 200, "ثلاثمائة": 300, "أربعمائة": 400, "اربعمائة": 400,
    "خمسمائة": 500, "ستمائة": 600, "سبعمائة": 700, "ثمانمائة": 800, "تسعمائة": 900,
    "ألف": 1000, "الف": 1000, "آلاف": 1000, "الاف": 1000,
    # --- Persian ---
    "یک": 1, "دو": 2, "سه": 3, "چهار": 4, "چار": 4, "پنج": 5,
    "شش": 6, "شیش": 6, "هفت": 7, "هشت": 8, "نه": 9, "ده": 10,
    "یازده": 11, "دوازده": 12, "سیزده": 13, "چهارده": 14, "پانزده": 15,
    "شانزده": 16, "هفده": 17, "هجده": 18, "نوزده": 19,
    "بیست": 20, "سی": 30, "چهل": 40, "پنجاه": 50, "شصت": 60,
    "هفتاد": 70, "هشتاد": 80, "نود": 90, "صد": 100, "سیصد": 300, "هزار": 1000,
}

# Surface forms that are also very common ordinary words; excluded only from the
# "strict" census (not from the actual instruction stream, which is mechanical).
HOMOGRAPH_SURFACES = ["نه", "ده", "شش", "ست", "سی", "احد", "واحد", "عشر", "سه"]


# ---------------------------------------------------------------------------
# Normalisation
# ---------------------------------------------------------------------------
_MAP = {
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ی", "ي": "ی",
    "ك": "ک", "ۀ": "ه", "ؤ": "و", "ئ": "ی", "ـ": "",
}


def norm(s):
    """Normalise a token to the matching space: NFKC, drop combining marks and
    tatweel, unify alef/yeh/kaf variants."""
    s = unicodedata.normalize("NFKC", s)
    out = []
    for ch in s:
        if unicodedata.category(ch) == "Mn":
            continue
        out.append(_MAP.get(ch, ch))
    return "".join(out)


CARDINALS = {}
for _k, _v in CARDINALS_RAW.items():
    CARDINALS[norm(_k)] = _v
HOMOGRAPHS_NORM = set(norm(x) for x in HOMOGRAPH_SURFACES)


def strip_wa(t):
    return t[1:] if len(t) > 1 and t[0] == "و" else t


def strip_al(t):
    return t[2:] if len(t) > 2 and t[:2] == "ال" else t


def card_value(normed):
    """Return (value, matched_key) if the normalized token denotes a cardinal,
    trying raw -> drop و -> drop ال -> drop both, in that frozen order."""
    for cand in (normed, strip_wa(normed), strip_al(normed),
                 strip_al(strip_wa(normed))):
        if cand in CARDINALS:
            return CARDINALS[cand], cand
    return None, None


def h_int(label):
    """Stable non-negative integer from a UTF-8 label via SHA-256."""
    return int(hashlib.sha256(label.encode("utf-8")).hexdigest(), 16)


def hash_order(n, prefix):
    """Indices 0..n-1 ordered by SHA-256 of f'{prefix}/{i}'."""
    return sorted(range(n), key=lambda i: hashlib.sha256(
        ("%s/%d" % (prefix, i)).encode("utf-8")).hexdigest())


# ---------------------------------------------------------------------------
# Loaders
# ---------------------------------------------------------------------------
def load_meta(raw):
    meta = {}
    with (raw / "records.csv").open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            meta[row["pin"]] = row
    return meta


def load_index(raw):
    """integer_id -> (abjad:int, normalized:str)."""
    idx = {}
    with (raw / "forms-index.tsv").open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            try:
                iid = int(parts[0])
                ab = int(parts[1])
            except ValueError:
                continue
            idx[iid] = (ab, parts[2])
    return idx


def load_records_tsv(raw):
    """pin -> dict(family, lang, split, total, ids[list[int]]). pin==family only,
    lang in LANGS."""
    recs = {}
    with (raw / "records.tsv").open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            t = line.split()
            if len(t) < 6:
                continue
            pin, family, lang, split = t[0], t[1], t[2], t[3]
            try:
                n = int(t[4])
            except ValueError:
                continue
            base = 5 + n
            if len(t) <= base:
                continue
            try:
                total = int(t[base])
            except ValueError:
                continue
            ids = t[base + 1: base + 1 + total]
            if len(ids) != total:
                continue
            if pin != family or lang not in LANGS:
                continue
            try:
                ids = [int(x) for x in ids]
            except ValueError:
                continue
            recs[pin] = {"family": family, "lang": lang, "split": split,
                         "total": total, "ids": ids}
    return recs


def stream_forms_tokens(raw, wanted_pins, wanted_local):
    """Single streaming pass over forms.tsv. For each pin in wanted_pins returns
    its token count; for each (pin, local_index) in wanted_local returns the
    original-script token. Rows are grouped by pin and ordered by paragraph."""
    buf = {}          # pin -> list of (paragraph_number, [tokens])
    order = []        # pins in first-seen order
    with (raw / "forms.tsv").open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            pin = parts[0]
            if pin not in wanted_pins:
                continue
            toks = [x for x in parts[2:] if x != ""]
            if not toks:
                continue
            try:
                pn = int(parts[1])
            except ValueError:
                pn = 0
            if pin not in buf:
                buf[pin] = []
                order.append(pin)
            buf[pin].append((pn, toks))
    counts = {}
    tokens_at = {}    # (pin, local_index0) -> token
    for pin, rows in buf.items():
        rows.sort(key=lambda r: r[0])
        flat = []
        for _pn, toks in rows:
            flat.extend(toks)
        counts[pin] = len(flat)
        for li in wanted_local.get(pin, ()):
            if 0 <= li < len(flat):
                tokens_at[(pin, li)] = flat[li]
    return counts, tokens_at


# ---------------------------------------------------------------------------
# Core
# ---------------------------------------------------------------------------
def main():
    if len(sys.argv) != 3:
        sys.stderr.write("usage: python3 -B study.py RAW OUT\n")
        return 2
    raw = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    meta = load_meta(raw)
    idx = load_index(raw)
    recs = load_records_tsv(raw)

    # --- Build the destination tape: eligible records sorted by pin. ----------
    pins = sorted(recs.keys())
    offset = {}          # pin -> 0-based number of tape tokens before this pin
    running = 0
    for pin in pins:
        offset[pin] = running
        running += recs[pin]["total"]
    tape_len = running

    def tape_pin_local(gpos0):
        """Map a 0-based tape position to (pin, local_index0) by binary search."""
        lo, hi = 0, len(pins) - 1
        ans = pins[0]
        while lo <= hi:
            mid = (lo + hi) // 2
            if offset[pins[mid]] <= gpos0:
                ans = pins[mid]
                lo = mid + 1
            else:
                hi = mid - 1
        return ans, gpos0 - offset[ans]

    # --- Census: detect numerals per record, compute FACE yield. --------------
    # instr[pin] = list of (local_pos0, value, abjad)   (in text order)
    instr = {}
    census = {"records": 0, "with_any_numeral": 0, "numeral_tokens": 0,
              "numeral_tokens_strict": 0, "skipped_tokens": 0,
              "per_record_counts": {}, "per_record_counts_strict": {}}
    cnt_hist = {}
    cnt_hist_strict = {}
    for pin in pins:
        ids = recs[pin]["ids"]
        found = []
        strict_n = 0
        for li, iid in enumerate(ids):
            entry = idx.get(iid)
            if entry is None:
                continue
            ab, nrm = entry
            val, key = card_value(nrm)
            if val is None:
                continue
            found.append((li, val, ab))
            if key not in HOMOGRAPHS_NORM:
                strict_n += 1
        instr[pin] = found
        census["records"] += 1
        census["numeral_tokens"] += len(found)
        census["numeral_tokens_strict"] += strict_n
        census["skipped_tokens"] += (len(ids) - len(found))
        if found:
            census["with_any_numeral"] += 1
        cnt_hist[len(found)] = cnt_hist.get(len(found), 0) + 1
        cnt_hist_strict[strict_n] = cnt_hist_strict.get(strict_n, 0) + 1
    census["per_record_counts"] = {str(k): cnt_hist[k] for k in sorted(cnt_hist)}
    census["per_record_counts_strict"] = {
        str(k): cnt_hist_strict[k] for k in sorted(cnt_hist_strict)}

    def face_positions(pin, limit):
        """0-based tape positions selected by FACE for this source, up to limit
        selections, staying on the tape."""
        base = offset[pin]
        pos = []
        s = 0
        for (_li, val, _ab) in instr[pin]:
            s += val
            g0 = base + s - 1
            if g0 >= tape_len:
                break
            pos.append(g0)
            if len(pos) >= limit:
                break
        return pos

    def abjad_positions(pin, limit):
        base = offset[pin]
        pos = []
        s = 0
        for (_li, _val, ab) in instr[pin]:
            s += ab
            g0 = base + s - 1
            if g0 >= tape_len:
                break
            pos.append(g0)
            if len(pos) >= limit:
                break
        return pos

    # --- Pick the strictest feasible threshold. -------------------------------
    def candidates_for(open_n, cont_n):
        need = open_n + cont_n
        cand = []
        for pin in pins:
            if len(instr[pin]) < need:
                continue
            fpos = face_positions(pin, need)
            if len(fpos) < need:
                continue   # ran past tape end
            cand.append(pin)
        # one per family (pin==family here, so already unique), structural sort
        cand.sort(key=lambda p: (-len(instr[p]),
                                 -sum(v for (_l, v, _a) in instr[p]),
                                 hashlib.sha256(p.encode("utf-8")).hexdigest()))
        return cand

    chosen = None
    cand_counts = {}
    for (o, c) in THRESHOLDS:
        cl = candidates_for(o, c)
        cand_counts["%d+%d" % (o, c)] = len(cl)
        if chosen is None and len(cl) >= MIN_CANDIDATES:
            chosen = (o, c, cl)
    insufficient = False
    if chosen is None:
        insufficient = True
        o, c = THRESHOLDS[-1]
        chosen = (o, c, candidates_for(o, c))
    OPEN, CONT, cand_list = chosen
    NEED = OPEN + CONT
    cand_list = cand_list[:MAX_CANDIDATES]

    # --- Build the cards for each candidate and arm. --------------------------
    # A "card" = dict(arm, source_pin, is_control, open_pos[0based], cont_pos,
    #                 open_order, cont_order) where *_order describes a word
    #                 permutation applied to open/cont (identity unless WORDS).
    cards = []

    def add_card(arm, pin, open_pos, cont_pos, is_control,
                 open_order=None, cont_order=None):
        cards.append({
            "arm": arm, "source_pin": pin, "is_control": is_control,
            "open_pos": list(open_pos), "cont_pos": list(cont_pos),
            "open_order": open_order, "cont_order": cont_order,
        })

    for pin in cand_list:
        fpos = face_positions(pin, NEED)
        f_open, f_cont = fpos[:OPEN], fpos[OPEN:NEED]
        # FACE
        add_card("FACE", pin, f_open, f_cont, False)
        # ABJAD (same sites, letters)
        apos = abjad_positions(pin, NEED)
        add_card("ABJAD", pin, apos[:OPEN], apos[OPEN:NEED], True)
        # STEPS: reorder exactly the NEED steps FACE used, so total distance is
        # identical and the path always fits where FACE did.
        face_steps = [v for (_li, v, _ab) in instr[pin]][:NEED]
        sperm = [face_steps[i] for i in
                 hash_order(len(face_steps), "units-steps-v1/%s" % pin)]
        spos, _s, _base = [], 0, offset[pin]
        for v in sperm:
            _s += v
            spos.append(_base + _s - 1)
        add_card("STEPS", pin, spos[:OPEN], spos[OPEN:NEED], True)
        # WORDS (same FACE words, reordered)
        oo = hash_order(len(f_open), "units-words-v1/%s/open" % pin)
        co = hash_order(len(f_cont), "units-words-v1/%s/cont" % pin)
        add_card("WORDS", pin, f_open, f_cont, True,
                 open_order=oo, cont_order=co)
        # PLAIN (intact consecutive run inside the source)
        total = recs[pin]["total"]
        span = max(1, total - NEED)
        start_local = h_int("units-plain-v1/%s" % pin) % span
        g0 = offset[pin] + start_local
        prun = [g0 + k for k in range(NEED) if g0 + k < tape_len]
        add_card("PLAIN", pin, prun[:OPEN], prun[OPEN:NEED], True)

    # --- Sensitivity plants: ordinary prose from non-candidate records. -------
    plant_pool = [p for p in pins
                  if p not in set(cand_list) and recs[p]["total"] >= NEED]
    plant_pool.sort(key=lambda p: hashlib.sha256(
        ("units-plant-v1/%s" % p).encode("utf-8")).hexdigest())
    for pin in plant_pool[:N_PLANTS]:
        total = recs[pin]["total"]
        span = max(1, total - NEED)
        start_local = h_int("units-plant-start-v1/%s" % pin) % span
        g0 = offset[pin] + start_local
        prun = [g0 + k for k in range(NEED) if g0 + k < tape_len]
        add_card("PLANT", pin, prun[:OPEN], prun[OPEN:NEED], True)

    # --- Gather every tape position we need, then fetch words in one pass. ----
    wanted_local = {}
    wanted_pins = set()

    def want(gpos0):
        p, li = tape_pin_local(gpos0)
        wanted_pins.add(p)
        wanted_local.setdefault(p, set()).add(li)

    for card in cards:
        for g in card["open_pos"]:
            want(g)
        for g in card["cont_pos"]:
            want(g)
    # Also verify token counts for every pin touched (offset validity).
    for p in list(wanted_pins):
        wanted_local.setdefault(p, set())
    counts, tokens_at = stream_forms_tokens(raw, wanted_pins, wanted_local)

    def word_at(gpos0):
        p, li = tape_pin_local(gpos0)
        # drop the card if the pin's forms count disagrees with records.tsv
        if counts.get(p) != recs[p]["total"]:
            return None
        return tokens_at.get((p, li))

    # --- Materialise card word lists; drop any card with a missing word. ------
    dropped = []
    built = []
    for card in cards:
        ow = [word_at(g) for g in card["open_pos"]]
        cw = [word_at(g) for g in card["cont_pos"]]
        # Require exactly OPEN/CONT real words so that card length never leaks
        # the arm and every comparison is matched in size.  Arms that overshoot
        # the tape end (e.g. large ABJAD jumps near the tape tail) are dropped
        # and recorded rather than shown short.
        if (len(ow) != OPEN or len(cw) != CONT
                or any(w is None for w in ow) or any(w is None for w in cw)):
            dropped.append({"arm": card["arm"], "source_pin": card["source_pin"],
                            "reason": "short_or_missing",
                            "open_len": len(ow), "cont_len": len(cw)})
            continue
        if card["open_order"] is not None:
            ow = [ow[i] for i in card["open_order"]]
        if card["cont_order"] is not None and card["cont_pos"]:
            cw = [cw[i] for i in card["cont_order"]]
        card["open_words"] = ow
        card["cont_words"] = cw
        built.append(card)

    # --- Assign card ids, then split into two decks keeping same-word -----
    # --- variants apart, then shuffle each deck by hash.                   -----
    for i, card in enumerate(built):
        card["card_id"] = i + 1  # provisional; renumbered after shuffle

    groups = {}
    for card in built:
        sig = hashlib.sha256(
            ("\u0001".join(sorted(card["open_words"]))).encode("utf-8")
        ).hexdigest()
        groups.setdefault(sig, []).append(card)

    deckA, deckB = [], []
    for sig in sorted(groups):
        members = groups[sig]
        members.sort(key=lambda cr: (cr["arm"], cr["source_pin"]))
        for j, card in enumerate(members):
            # members of the same word-set alternate decks; otherwise balance
            if j % 2 == 0:
                (deckA if len(deckA) <= len(deckB) else deckB).append(card)
            else:
                (deckB if len(deckB) <= len(deckA) else deckA).append(card)

    def finalize(deck, name):
        order = sorted(range(len(deck)), key=lambda i: hashlib.sha256(
            ("units-deck-v1/%s/%d" % (name, i)).encode("utf-8")).hexdigest())
        return [deck[i] for i in order]

    deckA = finalize(deckA, "A")
    deckB = finalize(deckB, "B")

    # Renumber card ids across the two shuffled decks (A then B).
    cards_out_A, cards_out_B = [], []
    cont_out = {}
    key_out = {}
    coord_out = {}
    cid = 0
    for deckname, deck, sink in (("A", deckA, cards_out_A),
                                 ("B", deckB, cards_out_B)):
        for card in deck:
            cid += 1
            card["card_id"] = cid
            sink.append({"card_id": cid,
                         "words": card["open_words"]})
            cont_out[str(cid)] = {"card_id": cid, "words": card["cont_words"]}
            key_out[str(cid)] = {"card_id": cid, "arm": card["arm"],
                                 "is_control": card["is_control"],
                                 "source_pin": card["source_pin"],
                                 "deck": deckname}
            coord_out[str(cid)] = {
                "card_id": cid, "arm": card["arm"],
                "source_pin": card["source_pin"],
                "source_offset": offset[card["source_pin"]],
                "open_pos": card["open_pos"], "cont_pos": card["cont_pos"],
                "open_order": card["open_order"], "cont_order": card["cont_order"],
            }

    # --- Summary (counts only, no passage text). ------------------------------
    arm_yield = {}
    for card in built:
        arm_yield[card["arm"]] = arm_yield.get(card["arm"], 0) + 1

    summary = {
        "rule_version": RULE_VERSION,
        "eligible_records": len(pins),
        "tape_tokens": tape_len,
        "census": census,
        "candidate_counts_by_threshold": cand_counts,
        "fielded_threshold": {"open": OPEN, "cont": CONT},
        "insufficient_material": insufficient,
        "candidates_used": len(cand_list),
        "candidate_cap": MAX_CANDIDATES,
        "min_candidates": MIN_CANDIDATES,
        "cards_built": len(built),
        "cards_dropped_for_missing_words": dropped,
        "cards_per_arm": arm_yield,
        "deck_sizes": {"A": len(cards_out_A), "B": len(cards_out_B)},
        "n_plants": min(N_PLANTS, len(plant_pool)),
        "langs": list(LANGS),
        "seeds": {
            "steps": "units-steps-v1/{pin}/{i}",
            "words": "units-words-v1/{pin}/{open|cont}",
            "plain_start": "units-plain-v1/{pin}",
            "plant": "units-plant-v1/{pin}",
            "deck": "units-deck-v1/{deck}/{i}",
        },
    }

    method = {
        "rule_version": RULE_VERSION,
        "cardinals": {k: v for k, v in sorted(CARDINALS.items())},
        "homograph_surfaces_excluded_from_strict_census":
            sorted(HOMOGRAPHS_NORM),
        "thresholds": THRESHOLDS,
        "arms": ["FACE", "ABJAD", "STEPS", "WORDS", "PLAIN", "PLANT"],
        "notes": "Compounds not combined; proclitics و/ال optionally stripped "
                 "in order raw->و->ال->both; destination = catalogue tape, "
                 "each source counts onward from its own first word.",
    }

    def dump(name, obj):
        with (out / name).open("w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=1, sort_keys=True)

    dump("summary.json", summary)
    dump("method.json", method)
    dump("cards_deckA.json", {"deck": "A", "cards": cards_out_A})
    dump("cards_deckB.json", {"deck": "B", "cards": cards_out_B})
    dump("continuation.json", {"note": "withheld second reading; open after "
                               "the openings are judged", "cards": cont_out})
    dump("key.json", {"private": True, "cards": key_out})
    dump("coordinates.json", {"private": True, "no_text": True,
                              "tape_tokens": tape_len, "cards": coord_out})
    return 0


if __name__ == "__main__":
    sys.exit(main())
