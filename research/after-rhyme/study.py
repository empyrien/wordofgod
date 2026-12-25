#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""End-rhythm onset alignment in rhymed prose.

Usage (supplied runner):  python3 -B study.py RAW OUT

Reads the pinned records under RAW, derives rhyme stops from sound (not from
paragraph marks), takes the free onset word after each stop, and assembles blind
decks of original-script cards plus matched controls, a sealed continuation and a
private key. It performs NO meaning scoring and writes NO interpretation.

See plan.md for the frozen procedure. Stdlib only; no network, no subprocess.
"""

import json
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path
from random import Random

# ----------------------------------------------------------------------------
# Pre-registered parameters (fixed before any result; see plan.md)
# ----------------------------------------------------------------------------
SEED = 20261224
GAP_MIN, GAP_MAX = 3, 40          # colon length bounds, in tokens
STOPS_MIN = 9                     # a record qualifies with >= this many stops
PRIMARY_LEN = 9                   # onsets in the opening reading (>= 8 words)
CONT_LEN = 9                      # onsets held back as the next passage
MIN_CAND, MAX_CAND = 24, 36       # candidates to keep
RESERVED_SPLIT = 0                # split withheld for replication
N_DECKS = 4
RHYME_LEN = 2                     # skeleton letters forming the rhyme key

# Minimal fixed proclitic list skipped when choosing an onset (normalized forms)
PROCLITICS = {"و", "ف", "ثم", "یا", "يا", "وا", "لا", "ولا", "ب", "ل"}

# Letter unification for the rhyme skeleton only (display keeps the original).
_UNIFY = {
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ؤ": "و", "ئ": "ي", "ء": "",
    "ى": "ي", "ة": "ه",
    "ک": "ك", "ی": "ي",          # Persian -> Arabic forms
}
_DROP = {"ـ", "‌", "‍", "‎", "‏"}  # tatweel, ZW* marks


def skeleton(tok: str) -> str:
    """Diacritic-free, unified letter skeleton used for the rhyme key."""
    out = []
    for ch in unicodedata.normalize("NFKC", tok):
        if ch in _DROP or unicodedata.combining(ch):
            continue
        ch = _UNIFY.get(ch, ch)
        if ch:
            out.append(ch)
    return "".join(out)


def rhyme_key(tok: str) -> str:
    s = skeleton(tok)
    return s[-RHYME_LEN:] if len(s) >= RHYME_LEN else s


_PROCLITIC_SK = {skeleton(p) for p in PROCLITICS}


def is_proclitic(normalized: str) -> bool:
    return skeleton(normalized) in _PROCLITIC_SK


# ----------------------------------------------------------------------------
# Input loading (defensive; records issues rather than crashing)
# ----------------------------------------------------------------------------
def load_records_csv(path: Path):
    """pin,family,panel,lang,split,words,paragraphs,unknown -> main records."""
    main = {}
    with path.open(encoding="utf-8") as fh:
        header = fh.readline()
        for line in fh:
            parts = line.rstrip("\n").split(",")
            if len(parts) < 5:
                continue
            pin, family, panel, lang, split = parts[0], parts[1], parts[2], parts[3], parts[4]
            if pin and pin == family:  # main pin == family records only
                main[pin] = {"panel": panel, "lang": lang, "split": split}
    return main


def load_forms_index(path: Path):
    """integer_id -> (abjad, normalized_word)."""
    idx = {}
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            try:
                tid = int(parts[0])
                abjad = int(parts[1])
            except ValueError:
                continue
            idx[tid] = (abjad, parts[2])
    return idx


def load_forms_tsv(path: Path, keep):
    """pin -> list of original tokens in global order (paragraph breaks dropped).

    Only pins in `keep` (the main records) are retained, to bound memory.
    """
    toks = defaultdict(list)
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:  # pin, paragraph_number, and at least one word
                continue
            pin = parts[0]
            if pin not in keep:
                continue
            words = [w for w in parts[2:] if w != ""]
            if not words:
                continue
            toks[pin].extend(words)
    return toks


def parse_records_tsv(path: Path):
    """Yield (pin, family, lang, split, endings, ids) per line.

    Layout: pin family lang split n ending1..endingN totalTokens id1..idT
    endingN == totalTokens. A separate totalTokens field may or may not be
    present; both arrangements are accepted.
    """
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            p = line.split()
            if len(p) < 6:
                continue
            pin, family, lang, split = p[0], p[1], p[2], p[3]
            try:
                n = int(p[4])
            except ValueError:
                continue
            rest = p[5:]
            if len(rest) < n:
                continue
            try:
                endings = [int(x) for x in rest[:n]]
            except ValueError:
                continue
            total = endings[-1] if endings else 0
            remaining = rest[n:]
            if len(remaining) == total + 1:        # explicit totalTokens field
                remaining = remaining[1:]
            elif len(remaining) != total:
                continue                            # length disagreement -> skip
            try:
                ids = [int(x) for x in remaining]
            except ValueError:
                continue
            yield pin, family, lang, split, endings, ids


# ----------------------------------------------------------------------------
# Core apparatus
# ----------------------------------------------------------------------------
def best_chain(keys):
    """Return (stop_positions, gap_variance, key) for the record's best chain.

    For each rhyme key, keep the longest run of consecutive occurrences whose
    gaps all lie in [GAP_MIN, GAP_MAX]. Choose the run with the most stops; ties
    by smaller gap variance, then lexicographic key, for determinism.
    """
    pos = defaultdict(list)
    for i, k in enumerate(keys):
        if k:
            pos[k].append(i)
    best_score = None   # (num_stops, -variance)
    best_key = None
    best_run_out = None
    best_var = None
    for k, ps in pos.items():
        if len(ps) < STOPS_MIN:
            continue
        run = [ps[0]]
        best_run = [ps[0]]
        for a, b in zip(ps, ps[1:]):
            if GAP_MIN <= (b - a) <= GAP_MAX:
                run.append(b)
            else:
                if len(run) > len(best_run):
                    best_run = run
                run = [b]
        if len(run) > len(best_run):
            best_run = run
        if len(best_run) < STOPS_MIN:
            continue
        gaps = [b - a for a, b in zip(best_run, best_run[1:])]
        mean = sum(gaps) / len(gaps) if gaps else 0.0
        var = sum((g - mean) ** 2 for g in gaps) / len(gaps) if gaps else 0.0
        score = (len(best_run), -var)
        if (best_score is None or score > best_score
                or (score == best_score and k < best_key)):
            best_score, best_key, best_run_out, best_var = score, k, best_run, var
    if best_run_out is None:
        return None
    return best_run_out, best_var, best_key


def onsets_from_stops(stops, normalized, limit):
    """First non-proclitic token after each stop, up to `limit` onsets.

    Returns list of global token indices chosen (the onset positions).
    """
    n = len(normalized)
    chosen = []
    for i, s in enumerate(stops):
        start = s + 1
        end = stops[i + 1] if i + 1 < len(stops) else n
        pick = None
        for j in range(start, end):
            if not is_proclitic(normalized[j]):
                pick = j
                break
        if pick is None:          # colon is all proclitics before the next stop
            if start < end:
                pick = start
            else:
                continue
        chosen.append(pick)
        if len(chosen) >= limit:
            break
    return chosen


def rotate(stops, offset, n):
    """Shift every stop by offset (cadence preserved). None if out of range."""
    shifted = [s + offset for s in stops]
    if shifted and 0 <= shifted[0] and shifted[-1] < n - 1:
        return shifted
    return None


# ----------------------------------------------------------------------------
# Build per-record material
# ----------------------------------------------------------------------------
def build_record(pin, meta_lang, split, ids, index, orig_tokens, rng):
    """Return a dict of apparatus output for one aligned record, or None."""
    if not ids or len(orig_tokens) != len(ids):
        return None
    normalized = [index.get(t, (0, ""))[1] for t in ids]
    abjad = [index.get(t, (0, ""))[0] for t in ids]
    keys = [rhyme_key(w) for w in normalized]
    bc = best_chain(keys)
    if bc is None:
        return None
    stops, var, key = bc
    n = len(ids)

    need = PRIMARY_LEN + CONT_LEN
    onset_idx = onsets_from_stops(stops, normalized, need)
    if len(onset_idx) < PRIMARY_LEN:
        return None

    prim = onset_idx[:PRIMARY_LEN]
    cont = onset_idx[PRIMARY_LEN:PRIMARY_LEN + CONT_LEN]
    jumps = [b - a for a, b in zip(prim, prim[1:])]

    # Rotation control: random offset, cadence preserved, up to a few tries.
    rot_idx = []
    for _ in range(12):
        off = rng.randint(GAP_MIN, GAP_MAX)
        sh = rotate(stops, off, n)
        if sh is None:
            continue
        cand = onsets_from_stops(sh, normalized, PRIMARY_LEN)
        if len(cand) >= PRIMARY_LEN and cand[:PRIMARY_LEN] != prim:
            rot_idx = cand[:PRIMARY_LEN]
            break

    def card(indices):
        return [orig_tokens[i] for i in indices]

    def coords(indices):
        return [{"g": i, "abjad": abjad[i]} for i in indices]

    out = {
        "pin": pin, "lang": meta_lang, "split": split,
        "stops": stops, "gap_var": round(var, 3), "rhyme_key": key,
        "n_tokens": n, "n_stops": len(stops),
        "primary": {"idx": prim, "tokens": card(prim), "coords": coords(prim),
                    "jumps": jumps},
        "continuation": {"idx": cont, "tokens": card(cont), "coords": coords(cont),
                         "len": len(cont)},
    }
    if rot_idx:
        out["rotation"] = {"idx": rot_idx, "tokens": card(rot_idx),
                           "coords": coords(rot_idx)}
    # A genuine contiguous prose run (sensitivity positive), interior placement.
    if n >= PRIMARY_LEN + 20:
        start = rng.randint(10, n - PRIMARY_LEN - 10)
        run = list(range(start, start + PRIMARY_LEN))
        out["prose_positive"] = {"idx": run, "tokens": card(run),
                                 "coords": coords(run)}
    return out


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    if len(sys.argv) != 3:
        print("usage: python3 -B study.py RAW OUT", file=sys.stderr)
        return 2
    raw = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    (out / "cards").mkdir(exist_ok=True)
    (out / "continuation").mkdir(exist_ok=True)
    (out / "continuation" / "reserved").mkdir(exist_ok=True)

    summary = {"params": {
        "seed": SEED, "gap_min": GAP_MIN, "gap_max": GAP_MAX,
        "stops_min": STOPS_MIN, "primary_len": PRIMARY_LEN,
        "cont_len": CONT_LEN, "min_cand": MIN_CAND, "max_cand": MAX_CAND,
        "reserved_split": RESERVED_SPLIT, "n_decks": N_DECKS,
        "rhyme_len": RHYME_LEN, "proclitics": sorted(PROCLITICS),
    }, "notes": []}

    required = ["records.csv", "forms.tsv", "forms-index.tsv", "records.tsv"]
    missing = [f for f in required if not (raw / f).exists()]
    if missing:
        summary["error"] = "missing input files: " + ", ".join(missing)
        (out / "summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        print(summary["error"], file=sys.stderr)
        return 1

    main_meta = load_records_csv(raw / "records.csv")
    index = load_forms_index(raw / "forms-index.tsv")
    orig = load_forms_tsv(raw / "forms.tsv", set(main_meta))
    rng = Random(SEED)

    qualified, reserved = [], []
    seen = aligned = 0
    for pin, family, lang, split, endings, ids in parse_records_tsv(raw / "records.tsv"):
        if pin != family or pin not in main_meta:   # main records only
            continue
        seen += 1
        toks = orig.get(pin)
        if toks is None or len(toks) != len(ids):
            continue
        aligned += 1
        rec = build_record(pin, main_meta[pin]["lang"], split, ids, index, toks, rng)
        if rec is None:
            continue
        if str(split) == str(RESERVED_SPLIT):
            reserved.append(rec)
        else:
            qualified.append(rec)

    # Label-free selection: apparatus quality only (stops, then gap regularity).
    qualified.sort(key=lambda r: (-r["n_stops"], r["gap_var"], r["pin"]))
    candidates = qualified[:MAX_CAND]
    summary["counts"] = {
        "main_records_seen": seen, "aligned": aligned,
        "qualified_nonreserved": len(qualified),
        "qualified_reserved": len(reserved),
        "candidates_kept": len(candidates),
    }
    if len(candidates) < MIN_CAND:
        summary["notes"].append(
            "insufficient material: %d qualifying candidates (< %d); thresholds "
            "were NOT lowered." % (len(candidates), MIN_CAND))

    # ---- Assemble blind items; separate same-word variants into distinct decks.
    key = {}            # card_number -> provenance (private)
    coords = {}         # card_number -> numeric positions only (no text)
    decks = {d: [] for d in range(N_DECKS)}
    cont_cards = {}     # candidate pin -> sealed continuation card
    reserved_cards = {} # reserved pin -> sealed candidate card

    nxt = 0

    def add_card(tokens, kind, rec, idx_field, deck):
        nonlocal nxt
        nxt += 1
        cid = nxt
        decks[deck].append((cid, tokens))
        key[str(cid)] = {"deck": deck, "kind": kind, "pin": rec["pin"],
                         "lang": rec["lang"], "split": rec["split"],
                         "rhyme_key": rec["rhyme_key"], "idx": idx_field}
        coords[str(cid)] = {"deck": deck, "idx": idx_field}
        return cid

    for i, rec in enumerate(candidates):
        base = i % N_DECKS
        prim = rec["primary"]
        # candidate and its same-word variants -> three different decks
        d_cand = base
        d_shuf = (base + 1) % N_DECKS
        d_rev = (base + 2) % N_DECKS
        add_card(prim["tokens"], "candidate", rec, prim["idx"], d_cand)

        shuffled = list(zip(prim["tokens"], prim["idx"]))
        rng.shuffle(shuffled)
        add_card([t for t, _ in shuffled], "order_shuffle", rec,
                 [j for _, j in shuffled], d_shuf)
        add_card(list(reversed(prim["tokens"])), "order_reverse", rec,
                 list(reversed(prim["idx"])), d_rev)

        if "rotation" in rec:       # different words -> free placement
            add_card(rec["rotation"]["tokens"], "rotation_control", rec,
                     rec["rotation"]["idx"], (base + 3) % N_DECKS)
        if "prose_positive" in rec:
            add_card(rec["prose_positive"]["tokens"], "prose_positive", rec,
                     rec["prose_positive"]["idx"], (base + 1) % N_DECKS)

        # sealed next passage, withheld from opening decks
        cont_cards[rec["pin"]] = {
            "tokens": rec["continuation"]["tokens"],
            "idx": rec["continuation"]["idx"],
            "len": rec["continuation"]["len"], "lang": rec["lang"],
        }

    # Reserved split: processed identically, withheld for replication.
    reserved.sort(key=lambda r: (-r["n_stops"], r["gap_var"], r["pin"]))
    for rec in reserved:
        reserved_cards[rec["pin"]] = {
            "primary_tokens": rec["primary"]["tokens"],
            "primary_idx": rec["primary"]["idx"],
            "continuation_tokens": rec["continuation"]["tokens"],
            "continuation_idx": rec["continuation"]["idx"],
            "lang": rec["lang"], "split": rec["split"],
            "rhyme_key": rec["rhyme_key"],
        }

    # Shuffle within each deck and emit numbered original-script cards.
    for d in range(N_DECKS):
        rng.shuffle(decks[d])
        lines = []
        for cid, tokens in decks[d]:
            lines.append("%d\t%s" % (cid, " ".join(tokens)))
        (out / "cards" / ("deck_%d.txt" % d)).write_text(
            "\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

    # Private key + label-free coordinates + sealed continuation / reserved.
    (out / "key.json").write_text(
        json.dumps(key, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "coordinates.json").write_text(
        json.dumps(coords, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "continuation" / "continuation.json").write_text(
        json.dumps(cont_cards, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "continuation" / "reserved" / "reserved.json").write_text(
        json.dumps(reserved_cards, ensure_ascii=False, indent=2), encoding="utf-8")

    summary["deck_sizes"] = {str(d): len(decks[d]) for d in range(N_DECKS)}
    summary["per_candidate"] = [{
        "pin": r["pin"], "lang": r["lang"], "split": r["split"],
        "n_stops": r["n_stops"], "gap_var": r["gap_var"],
        "jumps": r["primary"]["jumps"],
        "primary_coords": r["primary"]["coords"],
        "continuation_len": r["continuation"]["len"],
        "has_rotation": "rotation" in r,
        "has_prose_positive": "prose_positive" in r,
    } for r in candidates]
    (out / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("candidates=%d reserved=%d cards=%d (aligned %d/%d main)" % (
        len(candidates), len(reserved), nxt, aligned, seen))
    return 0


if __name__ == "__main__":
    sys.exit(main())
