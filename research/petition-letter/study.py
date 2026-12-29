#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Positive benchmark for one author letter-operation.

    python3 -B study.py RAW OUT

RAW  : directory holding records.csv, forms.tsv, forms-index.tsv (see protocol.md).
OUT  : a fresh output directory this script creates.

The operation, materials, controls, blind packet, continuation and failure criteria
are specified in protocol.md. This program only *builds the packet*; it draws no
conclusions. It is offline and uses the Python 3.9 standard library only: it opens
files solely under RAW, writes solely under OUT, and starts no network or subprocess.

Nothing in this file has been executed by its author. It is a reference implementation
for review and for running in the colleague's sandbox.
"""

import csv
import json
import os
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path
from random import Random

# ----------------------------------------------------------------------------- #
# Fixed parameters (see protocol.md).                                           #
# ----------------------------------------------------------------------------- #
SEED = 20261224            # documented; all randomness derives from this
MIN_RUN = 6                # a paragraph is a "run" with at least this many cues
CONT_LEN = 19              # length of a withheld continuation
MIN_CARDS = 24
MAX_CARDS = 40
DISCOVERY_SPLITS = {"0", "1", "2", "3"}   # split 4 reserved for independence
WINDOW_POOL_CAP = 400      # bound on stored ordinary-word streams
MAX_DISCOVERY = 8          # cap on type-D cards before trimming

# Cue word, normalized (protocol §11). Reported back so the colleague can verify.
CUE_NORM = "اسالك"

# The one documented target, used ONLY for the reproduction check (protocol §6).
SIX_NAMES = ["فرد", "حي", "قيوم", "حكم", "عدل", "قدوس"]


# ----------------------------------------------------------------------------- #
# Text helpers.                                                                 #
# ----------------------------------------------------------------------------- #
_TRANS = {
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ئ": "ي",
    "ؤ": "و",
    "ة": "ه", "ۀ": "ه",
}


def normalize_ar(s):
    """Approximate normalization (documented in protocol §11)."""
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = "".join(_TRANS.get(ch, ch) for ch in s)
    s = s.replace("ـ", "")  # tatweel
    return s


def base_letters(tok):
    """Split a token into base letters, each keeping its trailing combining marks."""
    out = []
    for ch in tok:
        if unicodedata.combining(ch) and out:
            out[-1] += ch
        else:
            out.append(ch)
    return out


def second_letter(tok):
    """Second base letter of a token (with its marks), or None if too short."""
    letters = base_letters(tok)
    if len(letters) >= 2:
        return letters[1]
    return None


def base_of(letter):
    """Normalized base character of a single carried letter (for reduction/screen)."""
    return normalize_ar(letter)


def reduce_consecutive(letters):
    """Collapse consecutive carried letters sharing a normalized base to one."""
    out = []
    prev = None
    for lt in letters:
        b = base_of(lt)
        if b != prev:
            out.append(lt)
            prev = b
    return out


def normalized_string(letters):
    return "".join(base_of(lt) for lt in letters)


# ----------------------------------------------------------------------------- #
# Loading.                                                                      #
# ----------------------------------------------------------------------------- #
def load_main_records(raw):
    """Return {pin: {'split':..., 'panel':..., 'lang':...}} for main records."""
    path = raw / "records.csv"
    mains = {}
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            pin = (row.get("pin") or "").strip()
            family = (row.get("family") or "").strip()
            if pin and pin == family:
                mains[pin] = {
                    "split": (row.get("split") or "").strip(),
                    "panel": (row.get("panel") or "").strip(),
                    "lang": (row.get("lang") or "").strip(),
                }
    return mains


def load_lexicon(raw):
    """Normalized word types of length >= 2 from forms-index.tsv (screen only)."""
    path = raw / "forms-index.tsv"
    lex = set()
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 3:
                w = normalize_ar(parts[2])
                if len(w) >= 2:
                    lex.add(w)
    return lex


def gate(seed_text):
    """Deterministic 0..(cap) hash gate for bounded window sampling."""
    h = 0
    for ch in seed_text:
        h = (h * 131 + ord(ch)) & 0xFFFFFFFF
    return h


def scan_forms(raw, mains):
    """Single stream over forms.tsv.

    Returns:
      cue_by_record: {pin: [(para, token_index, carried_letter), ...]} for every cue hit.
      window_streams: [(pin, para, [carried_letter,...])] bounded ordinary-word streams
                      from discovery splits (second letter of each >=2-letter token).
      cue_total: int, total cue occurrences seen in main records.
    """
    path = raw / "forms.tsv"
    cue_by_record = defaultdict(list)
    window_streams = []
    cue_total = 0
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue  # no tokens
            pin = parts[0].strip()
            meta = mains.get(pin)
            if meta is None:
                continue
            try:
                para = int(parts[1])
            except ValueError:
                continue
            tokens = parts[2:]

            # Cue hits: second letter of the word after each cue.
            # Cheap pre-filter before full normalization: every accepted spelling of
            # the cue contains the base consonants س ل ك.
            for i, tok in enumerate(tokens):
                if "س" in tok and "ل" in tok and "ك" in tok and normalize_ar(tok) == CUE_NORM:
                    cue_total += 1
                    if i + 1 < len(tokens):
                        sl = second_letter(tokens[i + 1])
                        if sl is not None:
                            cue_by_record[pin].append((para, i + 1, sl))

            # Ordinary-word stream for c3 windows (discovery splits only, bounded).
            if (meta["split"] in DISCOVERY_SPLITS
                    and len(window_streams) < WINDOW_POOL_CAP
                    and gate(pin + ":" + str(para)) % 7 == 0):
                stream = []
                for tok in tokens:
                    sl = second_letter(tok)
                    if sl is not None:
                        stream.append(sl)
                if len(stream) >= 2:
                    window_streams.append((pin, para, stream))

    return cue_by_record, window_streams, cue_total


# ----------------------------------------------------------------------------- #
# Run extraction.                                                               #
# ----------------------------------------------------------------------------- #
def build_runs(cue_by_record, mains):
    """Group cue hits into per-paragraph runs; attach the next-stretch continuation.

    A run is one paragraph with >= MIN_RUN cue hits. Its continuation is the next
    CONT_LEN carried letters of the same record (later paragraphs / later tokens).
    """
    runs = []
    for pin, hits in cue_by_record.items():
        hits = sorted(hits, key=lambda h: (h[0], h[1]))  # by (para, token index)
        by_para = defaultdict(list)
        for para, idx, lt in hits:
            by_para[para].append((idx, lt))
        for para in sorted(by_para):
            group = by_para[para]
            if len(group) < MIN_RUN:
                continue
            letters = [lt for _, lt in group]
            token_indices = [idx for idx, _ in group]
            # continuation: carried letters strictly after this paragraph in record order
            cont = [lt for (p, idx, lt) in hits if p > para][:CONT_LEN]
            runs.append({
                "pin": pin,
                "para": para,
                "token_indices": token_indices,
                "letters": letters,
                "continuation": cont,
                "split": mains[pin]["split"],
                "panel": mains[pin]["panel"],
                "lang": mains[pin]["lang"],
            })
    return runs


def screen_pieces(norm, lexicon):
    """Max number of consecutive lexicon pieces (len>=2) tiling the whole string, else 0."""
    n = len(norm)
    if n == 0:
        return 0
    best = [-1] * (n + 1)
    best[0] = 0
    for i in range(n):
        if best[i] < 0:
            continue
        for j in range(i + 2, n + 1):
            if norm[i:j] in lexicon and best[i] + 1 > best[j]:
                best[j] = best[i] + 1
    return best[n] if best[n] > 0 else 0


# ----------------------------------------------------------------------------- #
# Packet assembly.                                                              #
# ----------------------------------------------------------------------------- #
def shuffled_letters(letters, rng):
    order = list(letters)
    rng.shuffle(order)
    return order


def take_window(window_streams, length, used, rng):
    """Return carried letters for a length-matched c3 window, plus its continuation.

    Prefers an unused stream with >= 2*length letters (so a distinct continuation of
    the same length exists); falls back to any unused stream >= length.
    """
    order = list(range(len(window_streams)))
    rng.shuffle(order)
    # first pass: room for window + equal continuation
    for want_cont in (True, False):
        for k in order:
            if k in used:
                continue
            pin, para, stream = window_streams[k]
            need = length * 2 if want_cont else length
            if len(stream) >= need and len(stream) >= length:
                used.add(k)
                win = stream[:length]
                cont = stream[length:length * 2] if want_cont else []
                return pin, para, win, cont
    return None


def main():
    if len(sys.argv) != 3:
        sys.stderr.write("usage: python3 -B study.py RAW OUT\n")
        return 2
    raw = Path(sys.argv[1])
    out = Path(sys.argv[2])
    if not raw.is_dir():
        sys.stderr.write("RAW is not a directory: %s\n" % raw)
        return 2
    for needed in ("records.csv", "forms.tsv", "forms-index.tsv"):
        if not (raw / needed).is_file():
            sys.stderr.write("missing RAW/%s\n" % needed)
            return 2
    # Fresh OUT.
    if out.exists():
        if any(out.iterdir()):
            sys.stderr.write("OUT exists and is not empty: %s\n" % out)
            return 2
    else:
        out.mkdir(parents=True)

    rng = Random(SEED)

    mains = load_main_records(raw)
    lexicon = load_lexicon(raw)
    cue_by_record, window_streams, cue_total = scan_forms(raw, mains)
    runs = build_runs(cue_by_record, mains)

    # Reproduction check (protocol §6): any run whose reduced string == six names.
    expected_norm = normalize_ar("".join(SIX_NAMES))
    genuine = None
    for r in runs:
        reduced = reduce_consecutive(r["letters"])
        if normalized_string(reduced) == expected_norm:
            genuine = r
            break

    # Discovery runs: splits 0-3, not the reproduced one, best screen first.
    def run_norm(r):
        return normalized_string(reduce_consecutive(r["letters"]))

    discovery = [r for r in runs
                 if r["split"] in DISCOVERY_SPLITS and r is not genuine]
    discovery.sort(key=lambda r: (screen_pieces(run_norm(r), lexicon), len(r["letters"])),
                   reverse=True)
    discovery = discovery[:MAX_DISCOVERY]

    # Content cards: planted positives (B), genuine (A), discovery (D).
    content = []
    for name in (["".join(SIX_NAMES)] + SIX_NAMES):
        letters = base_letters(name)
        content.append({
            "type": "B", "subtype": "planted",
            "letters": letters, "continuation": None,
            "source": {"planted_target": name},
        })
    if genuine is not None:
        content.append({
            "type": "A", "subtype": "genuine_six_names",
            "letters": genuine["letters"], "continuation": genuine["continuation"],
            "source": {"pin": genuine["pin"], "para": genuine["para"],
                       "token_indices": genuine["token_indices"],
                       "split": genuine["split"]},
        })
    for r in discovery:
        content.append({
            "type": "D", "subtype": "discovery",
            "letters": r["letters"], "continuation": r["continuation"],
            "source": {"pin": r["pin"], "para": r["para"],
                       "token_indices": r["token_indices"], "split": r["split"]},
        })

    # Trim content so content*3 <= MAX_CARDS (drop discovery first).
    while len(content) * 3 > MAX_CARDS and any(c["type"] == "D" for c in content):
        for i in range(len(content) - 1, -1, -1):
            if content[i]["type"] == "D":
                del content[i]
                break

    cards = []
    used_windows = set()
    for c in content:
        # the content card
        cards.append(c)
        # c2 same-letters permutation
        cards.append({
            "type": "c2", "subtype": "letter_shuffle",
            "letters": shuffled_letters(c["letters"], rng), "continuation": None,
            "source": {"shuffled_from": c["type"]},
        })
        # c3 length-matched ordinary-word window
        w = take_window(window_streams, len(c["letters"]), used_windows, rng)
        if w is not None:
            pin, para, win, cont = w
            cards.append({
                "type": "c3", "subtype": "window",
                "letters": win, "continuation": cont,
                "source": {"pin": pin, "para": para},
            })

    # Pad with standalone windows to reach MIN_CARDS.
    while len(cards) < MIN_CARDS:
        # use a representative length from existing content, else 8
        length = len(content[0]["letters"]) if content else 8
        w = take_window(window_streams, length, used_windows, rng)
        if w is None:
            break
        pin, para, win, cont = w
        cards.append({
            "type": "c3", "subtype": "window_pad",
            "letters": win, "continuation": cont,
            "source": {"pin": pin, "para": para},
        })

    # Final cap.
    if len(cards) > MAX_CARDS:
        cards = cards[:MAX_CARDS]

    # Shuffle and number.
    rng.shuffle(cards)
    for n, c in enumerate(cards, start=1):
        c["card"] = n

    # ----- write outputs ----- #
    # cards.tsv : numbered original-script strings only
    with (out / "cards.tsv").open("w", encoding="utf-8") as fh:
        fh.write("card\tstring\n")
        for c in cards:
            fh.write("%d\t%s\n" % (c["card"], "".join(c["letters"])))

    # continuation.tsv : withheld, only where a continuation is defined
    with (out / "continuation.tsv").open("w", encoding="utf-8") as fh:
        fh.write("card\tcontinuation\n")
        for c in sorted(cards, key=lambda x: x["card"]):
            cont = c.get("continuation")
            if cont:
                fh.write("%d\t%s\n" % (c["card"], "".join(cont)))

    # coordinates.tsv : positions only, no extracted text
    with (out / "coordinates.tsv").open("w", encoding="utf-8") as fh:
        fh.write("card\tpin\tparagraph\ttoken_indices\trule\n")
        for c in sorted(cards, key=lambda x: x["card"]):
            src = c["source"]
            pin = src.get("pin", "(synthetic)")
            para = src.get("para", "")
            toks = src.get("token_indices", "")
            toks = ",".join(str(t) for t in toks) if toks else ""
            rule = "second-letter-after-cue" if c["type"] in ("A", "D") else c["subtype"]
            fh.write("%d\t%s\t%s\t%s\t%s\n" % (c["card"], pin, para, toks, rule))

    # key.json : private mapping
    key = {
        "seed": SEED,
        "parameters": {
            "MIN_RUN": MIN_RUN, "CONT_LEN": CONT_LEN,
            "DISCOVERY_SPLITS": sorted(DISCOVERY_SPLITS),
            "cue_normalized": CUE_NORM, "MAX_DISCOVERY": MAX_DISCOVERY,
        },
        "cards": [],
    }
    for c in sorted(cards, key=lambda x: x["card"]):
        key["cards"].append({
            "card": c["card"],
            "type": c["type"],
            "subtype": c["subtype"],
            "source": c["source"],
            "letters_normalized": normalized_string(c["letters"]),
            "screen_pieces": screen_pieces(normalized_string(c["letters"]), lexicon),
            "has_continuation": bool(c.get("continuation")),
        })
    with (out / "key.json").open("w", encoding="utf-8") as fh:
        json.dump(key, fh, ensure_ascii=False, indent=2)

    # summary.json : counts and parameters, NO card strings
    type_counts = defaultdict(int)
    for c in cards:
        type_counts[c["type"]] += 1
    summary = {
        "seed": SEED,
        "parameters": key["parameters"],
        "main_records": len(mains),
        "cue_occurrences_in_main_records": cue_total,
        "runs_with_min_cues": len(runs),
        "discovery_runs_examined_splits_0_3":
            len([r for r in runs if r["split"] in DISCOVERY_SPLITS]),
        "reproduction": {
            "six_names_reproduced": genuine is not None,
            "location": ({"pin": genuine["pin"], "paragraph": genuine["para"],
                          "split": genuine["split"]} if genuine else None),
            "expected_reduced_normalized": expected_norm,
        },
        "card_counts_by_type": dict(type_counts),
        "total_cards": len(cards),
        "screen_distribution": _screen_dist(cards, lexicon),
        "limits": [
            "main records only (pin == family)",
            "discovery and controls from splits 0-3; split 4 reserved",
            "reproduction check scans all splits",
            "records.tsv not used; paragraph order from forms.tsv",
            "normalization is the script's own scheme (protocol §11); "
            "verify cue_occurrences before trusting the packet",
        ],
        "failure_criteria": [
            "stop if planted/genuine positives do not out-read c2/c3 controls",
            "record c2/c3 acceptance as the false-positive rate",
            "a discovery (D) card is a lead only if it reads, beats controls, "
            "and its withheld continuation also reads",
        ],
    }
    with (out / "summary.json").open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)

    return 0


def _screen_dist(cards, lexicon):
    dist = defaultdict(lambda: defaultdict(int))
    for c in cards:
        p = screen_pieces(normalized_string(c["letters"]), lexicon)
        dist[c["type"]]["tileable" if p >= 2 else "not_tileable"] += 1
    return {t: dict(v) for t, v in dist.items()}


if __name__ == "__main__":
    sys.exit(main())
