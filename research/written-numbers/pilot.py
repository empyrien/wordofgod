#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pilot.py  --  "Does a *clean* written number choose the reading?" (pilot two)

Usage (supplied runner):   python3 -B pilot.py RAW OUT

A fresh pilot of the written-number proposal (see plan2.md). It differs from
phase one (study.py / plan.md) in four ways, each answering an audit finding:

  1. Sparse repeated ones  -> the instruction set drops every value-1 form, so
     there are no +1 steps and no runs that merely read consecutive words.
  2. Unwanted clerical entries -> a short, explicit homograph set H (the forms
     the prior audit named as ordinary words) is excluded.
  3. Author confound -> sources are drawn by fixed per-panel quotas (BB/BH/AB),
     and plants are balanced across panels.
  4. Unsaved provenance -> every step is saved as a triple
     (source numeral position, value, landing position), with the letter-sum.

Everything else (the catalogue "tape", face-value stepping, blinded decks) reuses
phase one's trusted layout. The rule, H, the proclitic order, the threshold and
the quotas are frozen; if support is thin the program records insufficiency and
emits whatever qualifies. It does NOT relax anything.

This program locates words and lays out blinded decks. It computes no language or
coherence score; nothing here is a result. Standard library only, no network, no
subprocess, deterministic.

RAW contains: records.csv, forms.tsv, forms-index.tsv, records.tsv (formats per
the study brief). OUT is created fresh.
"""

import sys
import csv
import json
import hashlib
import unicodedata
from pathlib import Path

RULE_VERSION = "clean-number-facevalue-v2"

# --------------------------------------------------------------------------
# Frozen parameters (see plan2.md). Never relaxed by the program.
# --------------------------------------------------------------------------
OPEN = 6
CONT = 3
NEED = OPEN + CONT                       # instructions required per source
QUOTA = {"BB": 2, "BH": 2, "AB": 2}      # supplying sources per panel
PLANTS_PER_PANEL = 2
PANELS = ("BB", "BH", "AB")
LANGS = ("ar", "fa")

# Cardinal lexicon (method vocabulary, not passage text). Same canonical
# spellings as phase one; value-1 entries are present here only so the rule can
# exclude them explicitly. The instruction set is built below from value >= 2.
CARDINALS_RAW = {
    # --- Arabic ones (value 1: excluded from instructions) ---
    "واحد": 1, "أحد": 1, "احد": 1, "واحدة": 1, "إحدى": 1, "احدى": 1,
    # --- Arabic units 2..10 ---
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
    # --- Persian ones (value 1: excluded) ---
    "یک": 1,
    # --- Persian units 2..10 ---
    "دو": 2, "سه": 3, "چهار": 4, "چار": 4, "پنج": 5,
    "شش": 6, "شیش": 6, "هفت": 7, "هشت": 8, "نه": 9, "ده": 10,
    # --- Persian teens ---
    "یازده": 11, "دوازده": 12, "سیزده": 13, "چهارده": 14, "پانزده": 15,
    "شانزده": 16, "هفده": 17, "هجده": 18, "نوزده": 19,
    # --- Persian tens / hundreds / thousand ---
    "بیست": 20, "سی": 30, "چهل": 40, "پنجاه": 50, "شصت": 60,
    "هفتاد": 70, "هشتاد": 80, "نود": 90, "صد": 100, "سیصد": 300, "هزار": 1000,
}

# Homograph surfaces the prior audit (note.md section 4) named as ordinary words.
# Excluded as clerical regardless of their nominal cardinal value.
HOMOGRAPH_SURFACES = [
    "نه", "ده", "ست", "سه", "شش", "عشر", "صد", "ستون", "سی", "الف", "هزار",
]

# --------------------------------------------------------------------------
# Normalisation (identical policy to phase one)
# --------------------------------------------------------------------------
_MAP = {
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ی", "ي": "ی",
    "ك": "ک", "ۀ": "ه", "ؤ": "و", "ئ": "ی", "ـ": "",
}


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    out = []
    for ch in s:
        if unicodedata.category(ch) == "Mn":
            continue
        out.append(_MAP.get(ch, ch))
    return "".join(out)


INSTR = {}                      # normalized form -> value, value >= 2 only
H_NORM = set(norm(x) for x in HOMOGRAPH_SURFACES)
for _k, _v in CARDINALS_RAW.items():
    nk = norm(_k)
    if _v >= 2 and nk not in H_NORM:
        INSTR[nk] = _v


def strip_wa(t):
    return t[1:] if len(t) > 1 and t[0] == "و" else t


def strip_al(t):
    return t[2:] if len(t) > 2 and t[:2] == "ال" else t


def classify(normed):
    """Return ('instr', value), ('excluded', None) or ('skip', None) for a
    normalized token, using the fixed proclitic order raw -> و -> ال -> both and
    first-match-wins against (H union INSTR)."""
    for cand in (normed, strip_wa(normed), strip_al(normed),
                 strip_al(strip_wa(normed))):
        if cand in H_NORM:
            return ("excluded", None)
        if cand in INSTR:
            return ("instr", INSTR[cand])
    return ("skip", None)


def h_int(label):
    return int(hashlib.sha256(label.encode("utf-8")).hexdigest(), 16)


def hash_order(n, prefix):
    return sorted(range(n), key=lambda i: hashlib.sha256(
        ("%s/%d" % (prefix, i)).encode("utf-8")).hexdigest())


# --------------------------------------------------------------------------
# Self-tests on constructed material (no file I/O). Abort the run on failure.
# --------------------------------------------------------------------------
def run_selftests():
    # Exclusion / inclusion of representative forms.
    assert classify(norm("احد"))[0] == "skip"        # value 1 -> not instruction
    assert classify(norm("واحد"))[0] == "skip"       # value 1
    assert classify(norm("نه"))[0] == "excluded"     # homograph "no"
    assert classify(norm("صد"))[0] == "excluded"     # homograph
    assert classify(norm("الف"))[0] == "excluded"    # letter name
    assert classify(norm("اربعون")) == ("instr", 40)
    assert classify(norm("نوزده")) == ("instr", 19)
    assert classify(norm("ثلاثة")) == ("instr", 3)
    assert classify(norm("واربعون")) == ("instr", 40)   # drop leading و
    assert classify(norm("الاربعون")) == ("instr", 40)  # drop leading ال
    assert classify(norm("عشر"))[0] == "excluded"    # bare teen-marker in H
    assert classify(norm("عشرة")) == ("instr", 10)   # full "ten" retained

    # Face stepping: start at the first numeral, advance by each value in order.
    sel = [(5, 3, 0), (9, 7, 0), (40, 4, 0)]   # (local_pos, value, abjad)
    c0 = sel[0][0]
    lands, c = [], c0
    for (_p, v, _a) in sel:
        c += v
        lands.append(c)
    assert lands == [8, 15, 19], lands        # 5+3, +7, +4
    assert all(lands[i] < lands[i + 1] for i in range(len(lands) - 1))

    # Run-length-matched reorder keeps the total distance and the multiset.
    vals = [3, 7, 4]
    perm = [vals[i] for i in hash_order(len(vals), "pilot-steps-v2/TEST")]
    assert sorted(perm) == sorted(vals) and sum(perm) == sum(vals)
    return True


# --------------------------------------------------------------------------
# Loaders (same parsing as phase one; panel taken from records.csv)
# --------------------------------------------------------------------------
def load_meta(raw):
    meta = {}
    with (raw / "records.csv").open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            meta[row["pin"]] = row
    return meta


def load_index(raw):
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


def load_records_tsv(raw, meta):
    """pin -> dict(panel, lang, split, total, ids). Eligible only: pin==family,
    lang in LANGS, panel in PANELS."""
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
            m = meta.get(pin)
            if m is None:
                continue
            panel = m.get("panel")
            if panel not in PANELS:
                continue
            try:
                ids = [int(x) for x in ids]
            except ValueError:
                continue
            recs[pin] = {"panel": panel, "lang": lang, "split": split,
                         "total": total, "ids": ids}
    return recs


def stream_forms_tokens(raw, wanted_pins, wanted_local):
    """One streaming pass over forms.tsv: per pin its token count, and the
    original-script token at each requested local index."""
    buf = {}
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
            buf.setdefault(pin, []).append((pn, toks))
    counts = {}
    tokens_at = {}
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


# --------------------------------------------------------------------------
# Core
# --------------------------------------------------------------------------
def main():
    if len(sys.argv) != 3:
        sys.stderr.write("usage: python3 -B pilot.py RAW OUT\n")
        return 2
    try:
        run_selftests()
    except AssertionError as exc:
        sys.stderr.write("self-test failed: %r\n" % (exc,))
        return 3

    raw = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    meta = load_meta(raw)
    idx = load_index(raw)
    recs = load_records_tsv(raw, meta)

    pins = sorted(recs.keys())
    offset = {}
    running = 0
    for pin in pins:
        offset[pin] = running
        running += recs[pin]["total"]
    tape_len = running

    def tape_pin_local(gpos0):
        lo, hi = 0, len(pins) - 1
        ans = pins[0] if pins else None
        while lo <= hi:
            mid = (lo + hi) // 2
            if offset[pins[mid]] <= gpos0:
                ans = pins[mid]
                lo = mid + 1
            else:
                hi = mid - 1
        return ans, gpos0 - offset[ans]

    def panel_of_tape_pos(gpos0):
        p, _li = tape_pin_local(gpos0)
        return recs[p]["panel"]

    # --- Detect instructions per record (text order). ---------------------
    instr = {}   # pin -> list of (local_pos0, value, abjad)
    census = {
        "eligible_records": 0, "instruction_tokens": 0,
        "excluded_homograph_tokens": 0, "skipped_tokens": 0,
        "records_with_any_instruction": 0,
    }
    per_panel_pool = {p: [] for p in PANELS}   # pins with >= NEED feasible
    per_panel_counts = {p: {"eligible": 0, "with_any": 0,
                            "with_ge_need": 0, "candidates": 0} for p in PANELS}

    for pin in pins:
        panel = recs[pin]["panel"]
        ids = recs[pin]["ids"]
        found = []
        n_excl = 0
        for li, iid in enumerate(ids):
            entry = idx.get(iid)
            if entry is None:
                census["skipped_tokens"] += 1
                continue
            ab, nrm = entry
            kind, val = classify(nrm)
            if kind == "instr":
                found.append((li, val, ab))
            elif kind == "excluded":
                n_excl += 1
            else:
                census["skipped_tokens"] += 1
        instr[pin] = found
        census["eligible_records"] += 1
        census["instruction_tokens"] += len(found)
        census["excluded_homograph_tokens"] += n_excl
        per_panel_counts[panel]["eligible"] += 1
        if found:
            census["records_with_any_instruction"] += 1
            per_panel_counts[panel]["with_any"] += 1

    def face_landings(pin, limit):
        """Global tape positions read by FACE, onward from the source's first
        instruction. None if fewer than `limit` instructions or runs off tape."""
        sel = instr[pin]
        if len(sel) < limit:
            return None
        c = offset[pin] + sel[0][0]
        lands = []
        for j in range(limit):
            c += sel[j][1]
            if c >= tape_len:
                return None
            lands.append(c)
        return lands

    def abjad_landings(pin, limit):
        sel = instr[pin]
        if len(sel) < limit:
            return None
        c = offset[pin] + sel[0][0]
        lands = []
        for j in range(limit):
            c += sel[j][2]
            if c >= tape_len:
                return None
            lands.append(c)
        return lands

    # --- Candidate pool per panel (fixed threshold; no relaxation). -------
    for pin in pins:
        panel = recs[pin]["panel"]
        if len(instr[pin]) >= NEED:
            per_panel_counts[panel]["with_ge_need"] += 1
            if face_landings(pin, NEED) is not None:
                per_panel_pool[panel].append(pin)
                per_panel_counts[panel]["candidates"] += 1

    def structural_key(pin):
        sel = instr[pin]
        return (-len(sel),
                -sum(v for (_l, v, _a) in sel[:NEED]),
                hashlib.sha256(pin.encode("utf-8")).hexdigest())

    chosen = []
    draws = {}
    for panel in PANELS:
        pool = sorted(per_panel_pool[panel], key=structural_key)
        take = pool[:QUOTA[panel]]
        chosen.extend(take)
        draws[panel] = {"quota": QUOTA[panel], "available": len(pool),
                        "drawn": len(take),
                        "shortfall": max(0, QUOTA[panel] - len(take))}

    insufficient = any(draws[p]["shortfall"] > 0 for p in PANELS)

    # --- Build cards. -----------------------------------------------------
    cards = []
    dropped = []

    def add_card(arm, pin, is_control, open_pos, cont_pos,
                 open_order=None, cont_order=None, steps=None):
        cards.append({
            "arm": arm, "source_pin": pin,
            "source_panel": recs[pin]["panel"], "is_control": is_control,
            "open_pos": list(open_pos), "cont_pos": list(cont_pos),
            "open_order": open_order, "cont_order": cont_order,
            "steps": steps,
        })

    for pin in chosen:
        sel = instr[pin]
        c0 = offset[pin] + sel[0][0]
        face_vals = [sel[j][1] for j in range(NEED)]
        face_abj = [sel[j][2] for j in range(NEED)]
        src_pos = [offset[pin] + sel[j][0] for j in range(NEED)]

        flands = face_landings(pin, NEED)
        face_steps = [[src_pos[j], face_vals[j], face_abj[j], flands[j]]
                      for j in range(NEED)]
        add_card("FACE", pin, False, flands[:OPEN], flands[OPEN:NEED],
                 steps=face_steps)

        # STEPS: run-length matched (same multiset, reordered, same start).
        order = hash_order(NEED, "pilot-steps-v2/%s" % pin)
        sperm = [face_vals[i] for i in order]
        c, slands = c0, []
        for v in sperm:
            c += v
            slands.append(c)
        if all(g < tape_len for g in slands):
            step_steps = [[None, sperm[j], None, slands[j]]
                          for j in range(NEED)]
            add_card("STEPS", pin, True, slands[:OPEN], slands[OPEN:NEED],
                     steps=step_steps)
        else:
            dropped.append({"arm": "STEPS", "source_pin": pin,
                            "reason": "ran_off_tape"})

        # PLAIN: word-position matched, intact run inside the FACE span.
        lo, hi = flands[0], flands[-1]
        span = hi - lo - NEED + 1
        if span >= 1:
            g0 = lo + (h_int("pilot-plain-v2/%s" % pin) % span)
        else:
            g0 = lo
        prun = [g0 + k for k in range(NEED)]
        if all(g < tape_len for g in prun):
            add_card("PLAIN", pin, True, prun[:OPEN], prun[OPEN:NEED])
        else:
            dropped.append({"arm": "PLAIN", "source_pin": pin,
                            "reason": "ran_off_tape"})

        # WORDS: same FACE words, reordered.
        oo = hash_order(OPEN, "pilot-words-v2/%s/open" % pin)
        co = hash_order(CONT, "pilot-words-v2/%s/cont" % pin)
        add_card("WORDS", pin, True, flands[:OPEN], flands[OPEN:NEED],
                 open_order=oo, cont_order=co)

        # ABJAD: unit control (not distance matched); may run off tape.
        alands = abjad_landings(pin, NEED)
        if alands is not None:
            abj_steps = [[src_pos[j], face_vals[j], face_abj[j], alands[j]]
                         for j in range(NEED)]
            add_card("ABJAD", pin, True, alands[:OPEN], alands[OPEN:NEED],
                     steps=abj_steps)
        else:
            dropped.append({"arm": "ABJAD", "source_pin": pin,
                            "reason": "ran_off_tape"})

    # --- Plants: intact prose, balanced across panels. --------------------
    chosen_set = set(chosen)
    plant_draws = {}
    for panel in PANELS:
        pool = [p for p in pins
                if p not in chosen_set and recs[p]["panel"] == panel
                and recs[p]["total"] >= NEED]
        pool.sort(key=lambda p: hashlib.sha256(
            ("pilot-plant-v2/%s" % p).encode("utf-8")).hexdigest())
        take = pool[:PLANTS_PER_PANEL]
        plant_draws[panel] = {"available": len(pool), "drawn": len(take)}
        for pin in take:
            total = recs[pin]["total"]
            span = max(1, total - NEED)
            start_local = h_int("pilot-plant-start-v2/%s" % pin) % span
            g0 = offset[pin] + start_local
            prun = [g0 + k for k in range(NEED) if g0 + k < tape_len]
            add_card("PLANT", pin, True, prun[:OPEN], prun[OPEN:NEED])

    # --- Fetch display words in one pass over forms.tsv. ------------------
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
    for p in list(wanted_pins):
        wanted_local.setdefault(p, set())
    counts, tokens_at = stream_forms_tokens(raw, wanted_pins, wanted_local)

    def word_at(gpos0):
        p, li = tape_pin_local(gpos0)
        if counts.get(p) != recs[p]["total"]:
            return None
        return tokens_at.get((p, li))

    # --- Materialise word lists; drop any card with a missing word. -------
    built = []
    for card in cards:
        ow = [word_at(g) for g in card["open_pos"]]
        cw = [word_at(g) for g in card["cont_pos"]]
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

    # --- Split into two decks keeping same-word variants apart; shuffle. --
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
            if j % 2 == 0:
                (deckA if len(deckA) <= len(deckB) else deckB).append(card)
            else:
                (deckB if len(deckB) <= len(deckA) else deckA).append(card)

    def finalize(deck, name):
        order = sorted(range(len(deck)), key=lambda i: hashlib.sha256(
            ("pilot-deck-v2/%s/%d" % (name, i)).encode("utf-8")).hexdigest())
        return [deck[i] for i in order]

    deckA = finalize(deckA, "A")
    deckB = finalize(deckB, "B")

    cards_out_A, cards_out_B = [], []
    cont_out, key_out, coord_out = {}, {}, {}
    cid = 0
    for deckname, deck, sink in (("A", deckA, cards_out_A),
                                 ("B", deckB, cards_out_B)):
        for card in deck:
            cid += 1
            card["card_id"] = cid
            sink.append({"card_id": cid, "words": card["open_words"]})
            cont_out[str(cid)] = {"card_id": cid, "words": card["cont_words"]}
            key_out[str(cid)] = {"card_id": cid, "arm": card["arm"],
                                 "is_control": card["is_control"],
                                 "source_pin": card["source_pin"],
                                 "source_panel": card["source_panel"],
                                 "deck": deckname}
            land_panels = [panel_of_tape_pos(g)
                           for g in (card["open_pos"] + card["cont_pos"])]
            coord_out[str(cid)] = {
                "card_id": cid, "arm": card["arm"],
                "source_pin": card["source_pin"],
                "source_panel": card["source_panel"],
                "source_offset": offset[card["source_pin"]],
                "open_pos": card["open_pos"], "cont_pos": card["cont_pos"],
                "open_order": card["open_order"],
                "cont_order": card["cont_order"],
                # per-step triples: [source numeral pos, value, abjad, landing]
                "steps": card["steps"],
                "landing_panels": land_panels,
            }

    # --- Receiving coverage: panel of each FACE landing, over drawn sources.
    receiver_panel = {p: 0 for p in PANELS}
    for card in built:
        if card["arm"] != "FACE":
            continue
        for g in (card["open_pos"] + card["cont_pos"]):
            receiver_panel[panel_of_tape_pos(g)] += 1

    arm_yield = {}
    for card in built:
        arm_yield[card["arm"]] = arm_yield.get(card["arm"], 0) + 1

    summary = {
        "rule_version": RULE_VERSION,
        "note": "counts only; no passage text; no result is claimed here",
        "fixed_threshold": {"open": OPEN, "cont": CONT, "need": NEED},
        "quota": QUOTA,
        "plants_per_panel": PLANTS_PER_PANEL,
        "eligible_records": len(pins),
        "tape_tokens": tape_len,
        "census": census,
        "supplying_coverage_by_panel": per_panel_counts,
        "source_draws_by_panel": draws,
        "insufficient_to_fill_quota": insufficient,
        "receiving_coverage_face_landings_by_panel": receiver_panel,
        "plant_draws_by_panel": plant_draws,
        "cards_built": len(built),
        "cards_per_arm": arm_yield,
        "cards_dropped": dropped,
        "deck_sizes": {"A": len(cards_out_A), "B": len(cards_out_B)},
        "instruction_lexicon_size": len(INSTR),
        "seeds": {
            "steps": "pilot-steps-v2/{pin}",
            "words": "pilot-words-v2/{pin}/{open|cont}",
            "plain": "pilot-plain-v2/{pin}",
            "plant": "pilot-plant-v2/{pin}",
            "deck": "pilot-deck-v2/{deck}/{i}",
        },
    }

    method = {
        "rule_version": RULE_VERSION,
        "instruction_cardinals_value_ge_2": {k: v for k, v in sorted(INSTR.items())},
        "excluded_homograph_surfaces": sorted(H_NORM),
        "value_1_forms_excluded": sorted(
            norm(k) for k, v in CARDINALS_RAW.items() if v == 1),
        "proclitic_order": ["raw", "drop و", "drop ال", "drop both"],
        "arms": ["FACE", "STEPS", "PLAIN", "WORDS", "ABJAD", "PLANT"],
        "notes": "value-1 forms dropped (no 'ones' runs); H excluded as clerical; "
                 "compounds not combined; destination = catalogue tape, each "
                 "source counts onward from its first instruction; thresholds and "
                 "quotas frozen and never relaxed.",
    }

    def dump(name, obj):
        with (out / name).open("w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=1, sort_keys=True)

    dump("summary.json", summary)
    dump("method.json", method)
    dump("cards_deckA.json", {"deck": "A", "cards": cards_out_A})
    dump("cards_deckB.json", {"deck": "B", "cards": cards_out_B})
    dump("continuation.json", {"note": "withheld second reading; open after the "
                               "openings are judged", "cards": cont_out})
    dump("key.json", {"private": True, "cards": key_out})
    dump("coordinates.json", {"private": True, "no_text": True,
                              "tape_tokens": tape_len,
                              "steps_are_triples":
                              "[source_numeral_pos, value, abjad, landing_pos]",
                              "cards": coord_out})
    return 0


if __name__ == "__main__":
    sys.exit(main())
