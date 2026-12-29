#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
proof.py  --  preparation and power for the cadence-reading pilot described in method.md.

Invocation (by the supplied runner):

    python3 -B proof.py RAW OUT

RAW is a directory holding records.csv, forms.tsv, forms-index.tsv, records.tsv
(see the format described in the study brief).  OUT is a directory to write into.

What this script does:
  1. Locates the two focal Tablets by a tolerant, replayed normalisation of their
     quoted incipits, and reports the matches (it refuses to guess when not unique).
  2. Applies the frozen cadence rule to build a masked reading packet: CAND, PERM,
     INTACT and INTACT-PERM cards, in a deterministic seeded order, plus a withheld key.
  3. Reports achievable observation counts, matched-pool size, per-arm residual length,
     and input digests.
  4. Computes the exact power of the sign test and the sensitivity-gate operating
     characteristics, which need no corpus and are always produced.

What this script does NOT do: it does not read, score, translate, or decide whether any
card is a sustained thought.  It makes no claim about data it cannot see.  Only the Python
standard library is used; no network, no subprocess, no outside imports.  It reads only RAW
and writes only inside OUT.
"""

import csv
import hashlib
import json
import math
import os
import random
import sys
import unicodedata

# ----------------------------------------------------------------------------- #
# Fixed, pre-registered settings.
# ----------------------------------------------------------------------------- #
SEED = 20261224
W_DEFAULT = 6
W_VARIANTS = (4, 6, 8)
POOL_CAP = 60          # cap on matched-pool Tablets kept in memory
CAND_CORPUS_CAP = 40   # cap on corpus Tablets contributing CAND windows for power
INTACT_TARGET = 12     # target number of benchmark pairs to prepare
ALPHA = 0.05

# The two incipits, quoted only to locate the records.
INCIPIT_A = "هو الظاهر الباهر المبین العلیم الخبیر یک تجلی از تجلیات اسم کریم"
INCIPIT_B = "هو الظاهر الناطق المقتدر العلیم الحکیم الحمد لله الذی اظهر بسلطانه ما اراد"
INCIPIT_MIN_PREFIX = 6  # require at least this many matching leading tokens, uniquely


# ----------------------------------------------------------------------------- #
# Normalisation (used only to locate records and to filter the matched pool).
# ----------------------------------------------------------------------------- #
_FOLD = {
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ٲ": "ا", "ٳ": "ا",
    "ى": "ی", "ي": "ی", "ك": "ک", "ة": "ه", "ؤ": "و", "ئ": "ی", "ء": "",
}
_STRIP = set()
for _cp in list(range(0x064B, 0x0653)) + [0x0670, 0x0653, 0x0654, 0x0655,
                                          0x0640, 0x200C, 0x200D, 0x200E,
                                          0x200F, 0xFEFF]:
    _STRIP.add(_cp)


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    out = []
    for ch in text:
        if ord(ch) in _STRIP:
            continue
        out.append(_FOLD.get(ch, ch))
    return "".join(out)


def norm_tokens(tokens):
    res = []
    for t in tokens:
        n = normalize(t)
        if n:
            res.append(n)
    return res


# ----------------------------------------------------------------------------- #
# Small IO helpers.
# ----------------------------------------------------------------------------- #
def sha256_of(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def read_records_csv(path):
    """Return dict pin -> metadata dict, or {} on failure."""
    meta = {}
    try:
        with open(path, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                pin = (row.get("pin") or "").strip()
                if not pin:
                    continue
                meta[pin] = {
                    "family": (row.get("family") or "").strip(),
                    "panel": (row.get("panel") or "").strip(),
                    "lang": (row.get("lang") or "").strip(),
                    "split": (row.get("split") or "").strip(),
                    "words": _to_int(row.get("words")),
                    "paragraphs": _to_int(row.get("paragraphs")),
                    "unknown": (row.get("unknown") or "").strip(),
                }
    except (OSError, csv.Error):
        return {}
    return meta


def _to_int(v):
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        return None


def iter_forms(path):
    """Yield (pin, paragraph_number:int, tokens:list[str]) from forms.tsv.

    Blank lines and rows with no tokens are skipped, as specified.
    """
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n").rstrip("\r")
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            pin = parts[0].strip()
            para = _to_int(parts[1])
            if not pin or para is None:
                continue
            tokens = [p for p in parts[2:] if p != ""]
            if not tokens:
                continue
            yield pin, para, tokens


# ----------------------------------------------------------------------------- #
# Incipit location.
# ----------------------------------------------------------------------------- #
def prefix_match_len(query_norm, cand_norm):
    n = 0
    for a, b in zip(query_norm, cand_norm):
        if a == b:
            n += 1
        else:
            break
    return n


def locate_incipits(openings_norm, openings_raw):
    """openings_norm: dict pin -> normalised paragraph-1 tokens.
    Returns dict label -> result dict."""
    results = {}
    for label, incipit in (("A", INCIPIT_A), ("B", INCIPIT_B)):
        q = norm_tokens(incipit.split())
        scored = []
        for pin, toks in openings_norm.items():
            m = prefix_match_len(q, toks)
            if m > 0:
                scored.append((m, pin))
        scored.sort(key=lambda x: (-x[0], x[1]))
        best = scored[0][0] if scored else 0
        top = scored[:3]
        winners = [pin for m, pin in scored if m == best] if scored else []
        unique = (best >= INCIPIT_MIN_PREFIX and len(winners) == 1)
        res = {
            "incipit_query_tokens": q,
            "best_prefix_len": best,
            "unique": bool(unique),
            "candidates": [
                {"pin": pin, "prefix_len": m,
                 "opening_raw": " ".join(openings_raw.get(pin, [])[:14])}
                for m, pin in top
            ],
        }
        res["pin"] = winners[0] if unique else None
        results[label] = res
    return results


# ----------------------------------------------------------------------------- #
# Cadence windows and packet construction.
# ----------------------------------------------------------------------------- #
def cadence_chain(para_tokens):
    """para_tokens: dict paragraph_number -> list[str]. Return list of final words."""
    return [para_tokens[p][-1] for p in sorted(para_tokens) if para_tokens[p]]


def shuffled(words, rng):
    w = list(words)
    rng.shuffle(w)
    # guard against the degenerate identity shuffle for short windows
    if len(w) > 1 and w == list(words):
        w[0], w[-1] = w[-1], w[0]
    return w


def mean_char_len(windows):
    if not windows:
        return None
    total = sum(len("".join(ws)) for ws in windows)
    return round(total / len(windows), 2)


# ----------------------------------------------------------------------------- #
# Exact power of the two-sided sign test and the sensitivity gate.
# ----------------------------------------------------------------------------- #
def two_sided_sign_p(d, k):
    """Exact two-sided sign-test p-value for k of d discordant pairs, null p=0.5."""
    if d == 0:
        return 1.0
    lo = min(k, d - k)
    tail = sum(math.comb(d, i) for i in range(lo + 1)) * (0.5 ** d)
    return min(1.0, 2.0 * tail)


def rejects(d, k, alpha):
    return d > 0 and two_sided_sign_p(d, k) <= alpha


def sign_test_power(n, a, b, alpha):
    """Exact power with n matched pairs; each independently favours CAND (a),
    favours control (b), or is concordant (1-a-b)."""
    c = 1.0 - a - b
    if c < -1e-12:
        return None
    total = 0.0
    for d in range(n + 1):
        conc = n - d
        for k in range(d + 1):
            coeff = math.comb(n, conc) * math.comb(d, k)
            prob = coeff * (a ** k) * (b ** (d - k)) * (c ** conc)
            if prob and rejects(d, k, alpha):
                total += prob
    return total


def min_n_for_power(target, a, b, alpha, nmax=120):
    for n in range(2, nmax + 1):
        p = sign_test_power(n, a, b, alpha)
        if p is not None and p >= target:
            return n
    return None


def binom_upper_tail(n, g, q):
    return sum(math.comb(n, i) * (q ** i) * ((1 - q) ** (n - i)) for i in range(g, n + 1))


def power_tables():
    scenarios = {
        "null_a=b=0.25": (0.25, 0.25),
        "weak_a=0.30_b=0.15": (0.30, 0.15),
        "moderate_a=0.45_b=0.10": (0.45, 0.10),
        "strong_a=0.55_b=0.03": (0.55, 0.03),
    }
    ns = [4, 6, 8, 10, 12, 16, 20, 24, 30, 40, 50]
    grid = {}
    for name, (a, b) in scenarios.items():
        grid[name] = {str(n): round(sign_test_power(n, a, b, ALPHA), 4) for n in ns}
    min_n = {
        "moderate_80pct": min_n_for_power(0.80, 0.45, 0.10, ALPHA),
        "strong_80pct": min_n_for_power(0.80, 0.55, 0.03, ALPHA),
        "moderate_90pct": min_n_for_power(0.90, 0.45, 0.10, ALPHA),
    }
    # sensitivity gate: pass >= g of B intact pairs, g = ceil(0.75 B)
    sens = {}
    for B in (4, 6, 8, 10, 12):
        g = math.ceil(0.75 * B)
        sens[str(B)] = {
            "gate_g": g,
            "P_pass": {("q=%.1f" % q): round(binom_upper_tail(B, g, q), 4)
                       for q in (0.6, 0.7, 0.8, 0.9, 1.0)},
        }
    return {
        "alpha": ALPHA,
        "note": ("Each matched pair independently favours CAND with prob a, favours the "
                 "matched control with prob b, else concordant. Exact sign-test power."),
        "scenarios": {k: {"a": v[0], "b": v[1]} for k, v in scenarios.items()},
        "power_by_n": grid,
        "min_n_for_power": min_n,
        "sensitivity_gate": sens,
    }


# ----------------------------------------------------------------------------- #
# Main.
# ----------------------------------------------------------------------------- #
def main(argv):
    if len(argv) < 3:
        sys.stderr.write("usage: python3 -B proof.py RAW OUT\n")
        return 2
    raw = argv[1]
    out = argv[2]
    os.makedirs(out, exist_ok=True)

    status = []
    rng = random.Random(SEED)

    summary = {
        "settings": {
            "seed": SEED, "w_default": W_DEFAULT, "w_variants": list(W_VARIANTS),
            "alpha": ALPHA, "intact_target": INTACT_TARGET,
            "pool_cap": POOL_CAP, "cand_corpus_cap": CAND_CORPUS_CAP,
        },
        "inputs": {},
        "located": {},
        "eligibility": {},
        "packet": {},
        "status": status,
    }

    path_records_csv = os.path.join(raw, "records.csv")
    path_forms = os.path.join(raw, "forms.tsv")

    summary["inputs"] = {
        "records_csv_sha256": sha256_of(path_records_csv),
        "forms_tsv_sha256": sha256_of(path_forms),
        "records_csv_present": os.path.exists(path_records_csv),
        "forms_tsv_present": os.path.exists(path_forms),
    }

    # Power tables never depend on the corpus; write them first so they always exist.
    power = power_tables()
    _write_json(os.path.join(out, "power.json"), power)
    status.append("power tables written")

    meta = read_records_csv(path_records_csv)
    if not meta:
        status.append("records.csv missing or unreadable; metadata-dependent steps skipped")
    summary["n_records_meta"] = len(meta)

    # ---- Pass 1: paragraph-1 openings for every record. ----
    openings_norm = {}
    openings_raw = {}
    forms_ok = os.path.exists(path_forms)
    if forms_ok:
        try:
            for pin, para, tokens in iter_forms(path_forms):
                if para == 1 and pin not in openings_norm:
                    openings_norm[pin] = norm_tokens(tokens[:20])
                    openings_raw[pin] = tokens[:20]
            status.append("pass 1 complete: %d openings read" % len(openings_norm))
        except OSError as exc:
            forms_ok = False
            status.append("forms.tsv read error in pass 1: %s" % exc)
    else:
        status.append("forms.tsv missing; packet construction skipped")

    # ---- Locate the two incipits. ----
    located = {}
    if openings_norm:
        located = locate_incipits(openings_norm, openings_raw)
        for label in ("A", "B"):
            info = located[label]
            pin = info["pin"]
            if pin and pin in meta:
                info["meta"] = meta[pin]
    summary["located"] = located

    focal_pins = [located[l]["pin"] for l in ("A", "B")
                  if located.get(l) and located[l].get("pin")]
    focal_families = set(meta[p]["family"] for p in focal_pins
                         if p in meta and meta[p].get("family"))

    # ---- Choose the matched pool: BH panel, fa, هو ال… frame, not focal family. ----
    pool = []
    if openings_norm and meta:
        for pin in sorted(openings_norm):
            m = meta.get(pin)
            if not m:
                continue
            if m.get("panel") != "BH" or m.get("lang") != "fa":
                continue
            if m.get("family") in focal_families:
                continue
            toks = openings_norm.get(pin, [])
            if len(toks) >= 2 and toks[0] == normalize("هو") and toks[1].startswith("ال"):
                pool.append(pin)
        pool = pool[:POOL_CAP]
    summary["packet"]["matched_pool_size"] = len(pool)

    # ---- Pass 2: gather full paragraphs for focal + pool pins. ----
    want = set(focal_pins) | set(pool)
    paras = {p: {} for p in want}
    if forms_ok and want:
        try:
            for pin, para, tokens in iter_forms(path_forms):
                if pin in want:
                    paras[pin][para] = tokens
            status.append("pass 2 complete: %d records loaded in full" % len(want))
        except OSError as exc:
            status.append("forms.tsv read error in pass 2: %s" % exc)

    # ---- Eligibility: achievable focal windows at each w. ----
    elig = {}
    for w in W_VARIANTS:
        per = {}
        for label, pin in (("A", focal_pins[0] if len(focal_pins) > 0 else None),
                           ("B", focal_pins[1] if len(focal_pins) > 1 else None)):
            if pin and paras.get(pin):
                chain = cadence_chain(paras[pin])
                n_open = len(chain) // w
                n_with_cont = max(0, (len(chain) - w) // w)  # tiles that have a next tile
                per[label] = {"chain_len": len(chain),
                              "opening_windows": n_open,
                              "windows_with_continuation": n_with_cont}
            else:
                per[label] = {"chain_len": None, "opening_windows": 0,
                              "windows_with_continuation": 0}
        per["focal_opening_windows_total"] = sum(
            per[l]["opening_windows"] for l in ("A", "B"))
        elig[str(w)] = per
    summary["eligibility"] = elig

    # ---- Build the masked packet at W_DEFAULT. ----
    # Each emitted card is an opening-stage window. The continuation of a CAND tile is
    # its neighbouring tile, itself a card in the packet, so no word is shown twice; the
    # KEY records the tile index and whether a neighbour exists, which makes the
    # continuation relation reproducible by a later grader.
    cards = []  # (stage, text, arm, pair_id, pin, family, detail)
    w = W_DEFAULT
    cand_lengths, intact_lengths = [], []

    def add_pair(ordered_words, pin, family, detail, arm_ordered, arm_perm):
        pid = "%s|%s|%s" % (arm_ordered, pin, detail)
        perm_words = shuffled(ordered_words, rng)
        cards.append(("open", " ".join(ordered_words), arm_ordered, pid, pin, family, detail))
        cards.append(("open", " ".join(perm_words), arm_perm, pid, pin, family, detail))

    # CAND windows: focal Tablets first, then matched corpus (for power), capped.
    cand_pins = list(focal_pins)
    for pin in pool:
        if len(cand_pins) >= 2 + CAND_CORPUS_CAP:
            break
        if pin not in cand_pins:
            cand_pins.append(pin)
    for pin in cand_pins:
        if not paras.get(pin):
            continue
        family = meta.get(pin, {}).get("family", "")
        is_focal = pin in focal_pins
        chain = cadence_chain(paras[pin])
        ntile = len(chain) // w
        for t in range(ntile):
            off = t * w
            win = chain[off:off + w]
            has_cont = (off + 2 * w) <= len(chain)
            detail = "cad:t%d:cont%d:focal%d" % (t, int(has_cont), int(is_focal))
            add_pair(win, pin, family, detail, "CAND", "PERM")
            cand_lengths.append(win)

    # INTACT benchmark windows: consecutive prose from matched-pool paragraphs.
    n_intact = 0
    for pin in pool:
        if n_intact >= INTACT_TARGET:
            break
        if not paras.get(pin):
            continue
        family = meta.get(pin, {}).get("family", "")
        for p in sorted(paras[pin]):
            toks = paras[pin][p]
            if len(toks) >= 2 * w:
                op = toks[0:w]
                detail = "intact:p%d:cont1" % p
                add_pair(op, pin, family, detail, "INTACT", "INTACT-PERM")
                intact_lengths.append(op)
                n_intact += 1
                break  # one benchmark pair per donor Tablet

    # Shuffle emission order so card_id reveals nothing about arm or source.
    order = list(range(len(cards)))
    rng.shuffle(order)

    if cards:
        key_rows = []
        card_rows = []
        for new_i, idx in enumerate(order, start=1):
            stage, text, arm, pid, pin, family, detail = cards[idx]
            cid = "C%04d" % new_i
            card_rows.append((cid, stage, text))
            key_rows.append((cid, arm, pid, stage, pin, family, detail))
        _write_tsv(os.path.join(out, "cards.tsv"),
                   ["card_id", "stage", "text"], card_rows)
        _write_tsv(os.path.join(out, "KEY.tsv"),
                   ["card_id", "arm", "pair_id", "stage", "pin", "family", "detail"],
                   key_rows)
        status.append("packet written: %d cards" % len(cards))
    else:
        status.append("no cards built (insufficient data); cards.tsv/KEY.tsv not written")

    # Count arms.
    arm_counts = {}
    for stage, text, arm, pid, pin, family, detail in cards:
        arm_counts[arm] = arm_counts.get(arm, 0) + 1
    summary["packet"].update({
        "window_length_w": w,
        "n_cards": len(cards),
        "arm_counts": arm_counts,
        "n_cand_pairs_opening": sum(1 for c in cards if c[2] == "CAND"),
        "n_intact_pairs_opening": sum(1 for c in cards if c[2] == "INTACT"),
        "mean_char_len": {
            "CAND": mean_char_len(cand_lengths),
            "PERM": mean_char_len(cand_lengths),
            "INTACT": mean_char_len(intact_lengths),
            "INTACT-PERM": mean_char_len(intact_lengths),
        },
    })

    # ---- Adequacy verdict. ----
    focal_N = elig.get(str(w), {}).get("focal_opening_windows_total", 0)
    corpus_N = summary["packet"]["n_cand_pairs_opening"]
    pw_focal = sign_test_power(focal_N, 0.45, 0.10, ALPHA) if focal_N else 0.0
    pw_corpus = sign_test_power(min(corpus_N, 50), 0.45, 0.10, ALPHA) if corpus_N else 0.0
    min_moderate = power["min_n_for_power"]["moderate_80pct"]
    summary["verdict"] = {
        "focal_opening_windows": focal_N,
        "focal_power_moderate_effect": round(pw_focal, 4),
        "corpus_opening_cand_pairs": corpus_N,
        "corpus_power_moderate_effect(capped_n=50)": round(pw_corpus, 4),
        "min_n_for_80pct_moderate": min_moderate,
        "focal_pilot_adequate": bool(focal_N and pw_focal >= 0.80),
        "reading": (
            "A pilot confined to the two Tablets is adequately powered only if "
            "focal_power_moderate_effect >= 0.80. Otherwise register the two Tablets as "
            "focal cases and draw the power-bearing sample from the matched pool under the "
            "same frozen rule, or report the two-Tablet result descriptively with this "
            "power limit stated. See method.md."),
    }

    _write_json(os.path.join(out, "summary.json"), summary)

    # Short human-readable line to stdout.
    a = located.get("A", {}).get("pin")
    b = located.get("B", {}).get("pin")
    sys.stdout.write(
        "located A=%s B=%s | matched_pool=%d | focal_windows(w=%d)=%d power=%.3f | "
        "corpus_cand_pairs=%d | min_n(80%%,moderate)=%s\n"
        % (a, b, len(pool), w, focal_N, pw_focal, corpus_N, str(min_moderate)))
    return 0


def _write_json(path, obj):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")


def _write_tsv(path, header, rows):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\t".join(header) + "\n")
        for row in rows:
            fh.write("\t".join("" if x is None else str(x) for x in row) + "\n")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
