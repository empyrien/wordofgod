#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Closing-count selection: do paragraph-final words equal their paragraph length?

Usage (as the supplied runner invokes it):

    python3 -B measure.py RAW OUT

Two independent constraints narrow the word stream, read in document order:
  A (structural): keep the final word of each paragraph.
  B (measurement): keep it only if its abjad value equals the paragraph word-count.

The script writes a structural independence census (its primary, language-free result)
and a blind reader packet (the secondary question). It never judges language and never
selects, orders, or keeps anything because it reads well. See selection.md.

Offline, Python 3.9 standard library only. No network, no subprocess, no outside imports.
RAW files are read only as text; nothing in RAW is executed or imported.
"""

import sys
import os
import json
import hashlib
import random
from collections import Counter, defaultdict

# --------------------------------------------------------------------------- #
# Frozen parameters (documented in selection.md).                             #
# --------------------------------------------------------------------------- #
SALT = b"closing-count/v1"
POSITION_CUES = ("final", "initial", "interior")  # structural cues, same measurement
PRIMARY_CUE = "final"
TOL = 0                 # exact equality value == length; >0 widens to a band (sensitivity)
MINRUN = 4              # survivors needed for a reader candidate
READER_SPLIT = "1"      # reserved split for the blind packet (string, as read from files)
DECK_SIZE = 8
B_PERM = 500            # permutation replicates for the pooled null p-value
N_CAND = 48             # cap on reader candidates
PROSE_MINLEN = 4        # shortest prose anchor to keep in the pool
PROSE_POOL = 120        # cap on prose-source paragraphs held in memory

REQUIRED = ("records.csv", "records.tsv", "forms.tsv", "forms-index.tsv")


# --------------------------------------------------------------------------- #
# Small deterministic helpers.                                                #
# --------------------------------------------------------------------------- #
def dig_int(*parts):
    """A stable 64-bit integer digest of SALT + parts (for order/choice, never scoring)."""
    h = hashlib.blake2b(SALT, digest_size=8)
    for p in parts:
        h.update(str(p).encode("utf-8"))
        h.update(b"\x1f")
    return int.from_bytes(h.digest(), "big")


def sha256_of(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest(), os.path.getsize(path)
    except OSError:
        return None, None


def write_json(path, obj):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")


# --------------------------------------------------------------------------- #
# Loaders.                                                                     #
# --------------------------------------------------------------------------- #
def load_forms_index(path):
    """id -> abjad value (int). Malformed/blank rows are skipped and counted."""
    idmap = {}
    skipped = 0
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                skipped += 1
                continue
            try:
                idmap[int(parts[0])] = int(parts[1])
            except ValueError:
                skipped += 1
    return idmap, skipped


def load_records_csv(path):
    """pin -> dict of metadata. Parsed with the stdlib csv reader (comma-delimited)."""
    import csv
    meta = {}
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            pin = (row.get("pin") or "").strip()
            if pin:
                meta[pin] = {
                    "family": (row.get("family") or "").strip(),
                    "panel": (row.get("panel") or "").strip() or "?",
                    "lang": (row.get("lang") or "").strip() or "?",
                    "split": (row.get("split") or "").strip(),
                }
    return meta


def forms_paragraph_counts(path):
    """pin -> {paragraph:int -> token_count}. Blank rows and rows with no tokens skipped."""
    counts = defaultdict(dict)
    empty_rows = 0
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                empty_rows += 1
                continue
            pin = parts[0]
            try:
                para = int(parts[1])
            except ValueError:
                empty_rows += 1
                continue
            toks = [t for t in parts[2:] if t != ""]
            if not toks:
                empty_rows += 1
                continue
            counts[pin][para] = len(toks)
    return counts, empty_rows


def forms_tokens_for(path, wanted_pins):
    """pin -> {paragraph -> [written tokens]} restricted to wanted_pins (low memory)."""
    out = defaultdict(dict)
    if not wanted_pins:
        return out
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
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
            try:
                para = int(parts[1])
            except ValueError:
                continue
            toks = [t for t in parts[2:] if t != ""]
            if toks:
                out[pin][para] = toks
    return out


def parse_record_line(line):
    """Return a dict for one records.tsv line, or None if malformed.

    Layout: pin family lang split n end_1..end_n total id_1..id_total
    """
    t = line.split()
    if len(t) < 6:
        return None
    pin, family, lang, split = t[0], t[1], t[2], t[3]
    try:
        n = int(t[4])
    except ValueError:
        return None
    if n < 1 or len(t) < 5 + n + 1:
        return None
    try:
        endings = [int(x) for x in t[5:5 + n]]
    except ValueError:
        return None
    try:
        total = int(t[5 + n])
    except ValueError:
        return None
    ids = t[6 + n:6 + n + total]
    if len(ids) != total or total < 1:
        return None
    if endings[-1] != total:
        return None
    # paragraph lengths from cumulative endings
    lens = [endings[0]] + [endings[i] - endings[i - 1] for i in range(1, n)]
    if any(L <= 0 for L in lens) or sum(lens) != total:
        return None
    return {"pin": pin, "family": family, "lang": lang, "split": split,
            "n": n, "endings": endings, "lens": lens, "total": total, "ids": ids}


# --------------------------------------------------------------------------- #
# Cue positions and values.                                                    #
# --------------------------------------------------------------------------- #
def cue_global_index(cue, base, L, pin, p):
    """1-based global word index within the record for a paragraph's cue word."""
    if cue == "final":
        return base + L
    if cue == "initial":
        return base + 1
    # interior: a digest-chosen position in 1..L, language-free
    return base + 1 + (dig_int("interior", pin, p) % L)


def value_at(ids, idmap, gidx1):
    """Abjad value at 1-based global index, or None if the token is unknown/non-int."""
    s = ids[gidx1 - 1]
    try:
        iid = int(s)
    except ValueError:
        return None
    return idmap.get(iid)  # None if id absent from forms-index (unknown token)


# --------------------------------------------------------------------------- #
# Census statistics.                                                           #
# --------------------------------------------------------------------------- #
def analytic_E(vals, lens):
    """Exact mean matches under a uniform permutation of lengths within the record."""
    P = len(vals)
    if P == 0:
        return 0.0
    n = Counter(vals)
    m = Counter(lens)
    s = 0
    for x, nx in n.items():
        mx = m.get(x)
        if mx:
            s += nx * mx
    return s / P


def observed_H(vals, lens, tol):
    if tol == 0:
        return sum(1 for a, L in zip(vals, lens) if a == L)
    return sum(1 for a, L in zip(vals, lens) if abs(a - L) <= tol)


def census_for(records_cue, lang_filter, tol, rng, b_perm):
    """Aggregate H, E and a pooled permutation p over records (optionally one language)."""
    group = []
    for rec in records_cue:
        if lang_filter is not None and rec["lang"] != lang_filter:
            continue
        if rec["vals"]:
            group.append((rec["vals"], rec["lens"]))
    paragraphs = sum(len(v) for v, _ in group)
    H = sum(observed_H(v, L, tol) for v, L in group)
    E = sum(analytic_E(v, L) for v, L in group)
    result = {"records": len(group), "paragraphs_used": paragraphs,
              "H_observed": H, "E_independence": round(E, 4)}
    if b_perm and group:
        ge = 0
        null_tot = 0.0
        null_max = 0
        for _ in range(b_perm):
            tot = 0
            for vals, lens in group:
                shuffled = list(lens)
                rng.shuffle(shuffled)
                if tol == 0:
                    tot += sum(1 for a, L in zip(vals, shuffled) if a == L)
                else:
                    tot += sum(1 for a, L in zip(vals, shuffled) if abs(a - L) <= tol)
            null_tot += tot
            null_max = max(null_max, tot)
            if tot >= H:
                ge += 1
        result["perm_B"] = b_perm
        result["perm_p_ge"] = round((ge + 1) / (b_perm + 1), 5)
        result["perm_mean"] = round(null_tot / b_perm, 4)
        result["perm_max"] = null_max
    return result


def self_test(rng):
    """Check analytic_E against a brute permutation count on a tiny synthetic array."""
    vals = [3, 5, 5, 2]
    lens = [5, 3, 2, 9]
    import itertools
    perms = list(itertools.permutations(range(len(lens))))
    brute = sum(sum(1 for i, pi in enumerate(perm) if vals[i] == lens[pi])
                for perm in perms) / len(perms)
    approx = analytic_E(vals, lens)
    return {"analytic_E": round(approx, 6), "brute_E": round(brute, 6),
            "agree": abs(approx - brute) < 1e-9}


# --------------------------------------------------------------------------- #
# Reader packet (secondary; guarded so the census always survives).           #
# --------------------------------------------------------------------------- #
def build_packet(candidates, prose_pool, forms_tokens, idmap, panels):
    """Assemble blinded cards; returns (cards, key, coords, tallies)."""
    arms = []  # each: dict(arm, lang, pin, words(list of written str), coords(list))

    # order candidates deterministically and cap
    candidates = sorted(candidates, key=lambda c: dig_int("cand", c["pin"]))[:N_CAND]
    prose_by_len = defaultdict(list)
    for pe in prose_pool:
        prose_by_len[pe["length"]].append(pe)

    def prose_for(length, avoid_pin):
        # smallest pooled paragraph at least this long, not from avoid_pin
        for L in sorted(k for k in prose_by_len if k >= length):
            for pe in prose_by_len[L]:
                if pe["pin"] != avoid_pin and pe["pin"] in forms_tokens \
                        and pe["para"] in forms_tokens[pe["pin"]]:
                    toks = forms_tokens[pe["pin"]][pe["para"]]
                    if len(toks) >= length:
                        return pe, toks[:length]
        return None, None

    for c in candidates:
        pin, lang = c["pin"], c["lang"]
        panel = panels.get(pin, "?")
        toks_by_para = forms_tokens.get(pin, {})
        words, coords = [], []
        ok = True
        for (para, L, abj) in c["survivors"]:
            toks = toks_by_para.get(para)
            if not toks or len(toks) != L:
                ok = False
                break
            words.append(toks[-1])  # final written token
            coords.append({"pin": pin, "panel": panel, "lang": lang, "paragraph": para,
                           "position_in_paragraph": L, "abjad": abj, "paragraph_length": L})
        if not ok or len(words) < MINRUN:
            continue

        # sieve (the reading)
        arms.append({"arm": "sieve", "lang": lang, "pin": pin,
                     "words": list(words), "coords": list(coords)})
        # reorder: digest-reversed (a fixed order of the same words)
        order = sorted(range(len(words)), key=lambda i: dig_int("rev", pin, i), reverse=True)
        arms.append({"arm": "reorder", "lang": lang, "pin": pin,
                     "words": [words[i] for i in order],
                     "coords": [coords[i] for i in order]})
        # scramble: digest shuffle of the same words
        order2 = sorted(range(len(words)), key=lambda i: dig_int("scr", pin, i))
        arms.append({"arm": "scramble", "lang": lang, "pin": pin,
                     "words": [words[i] for i in order2],
                     "coords": [coords[i] for i in order2]})
        # prose anchor of equal length from a different record
        pe, ptoks = prose_for(len(words), pin)
        if pe is not None:
            pcoords = []
            for off in range(len(ptoks)):
                gidx = pe["base"] + 1 + off
                pcoords.append({"pin": pe["pin"], "panel": panels.get(pe["pin"], "?"),
                                "lang": pe["lang"], "paragraph": pe["para"],
                                "position_in_paragraph": off + 1,
                                "abjad": pe["abjad"][off] if off < len(pe["abjad"]) else None,
                                "paragraph_length": pe["length"]})
            arms.append({"arm": "prose", "lang": pe["lang"], "pin": pe["pin"],
                         "words": list(ptoks), "coords": pcoords})

    # collapse identical strings, carrying all roles
    collapsed = {}
    for a in arms:
        text = " ".join(a["words"])
        key = (a["lang"], text)
        if key not in collapsed:
            collapsed[key] = {"lang": a["lang"], "text": text,
                              "roles": [], "coords": a["coords"]}
        collapsed[key]["roles"].append({"arm": a["arm"], "pin": a["pin"]})

    items = list(collapsed.values())
    items.sort(key=lambda it: dig_int("card", it["lang"], it["text"]))

    cards, key_map, coord_rows = [], {}, []
    by_lang = defaultdict(list)
    for idx, it in enumerate(items):
        by_lang[it["lang"]].append((idx, it))
    card_no = 0
    arm_counts = Counter()
    lang_counts = Counter()
    for lang in sorted(by_lang):
        bucket = by_lang[lang]
        for pos, (idx, it) in enumerate(bucket):
            card_no += 1
            deck = "%s-%d" % (lang, pos // DECK_SIZE)
            cards.append({"deck": deck, "card": card_no, "lang": lang, "text": it["text"]})
            key_map[str(card_no)] = {"deck": deck, "lang": lang, "roles": it["roles"]}
            lang_counts[lang] += 1
            for r in it["roles"]:
                arm_counts[r["arm"]] += 1
            for slot, co in enumerate(it["coords"], start=1):
                row = dict(co)
                row["card"] = card_no
                row["slot"] = slot
                coord_rows.append(row)
    tallies = {"cards": len(cards), "decks": len(set(c["deck"] for c in cards)),
               "arm_card_roles": dict(arm_counts), "by_lang": dict(lang_counts)}
    return cards, key_map, coord_rows, tallies


# --------------------------------------------------------------------------- #
# Main.                                                                        #
# --------------------------------------------------------------------------- #
def main(argv):
    if len(argv) != 3:
        sys.stderr.write("usage: python3 -B measure.py RAW OUT\n")
        return 2
    raw, out = argv[1], argv[2]
    os.makedirs(out, exist_ok=True)

    summary = {"status": "ok", "script": "measure.py", "salt": SALT.decode("ascii"),
               "params": {"position_cues": list(POSITION_CUES), "primary_cue": PRIMARY_CUE,
                          "tol": TOL, "minrun": MINRUN, "reader_split": READER_SPLIT,
                          "deck_size": DECK_SIZE, "b_perm": B_PERM, "n_cand": N_CAND},
               "inputs": {}, "notes": []}

    paths = {name: os.path.join(raw, name) for name in REQUIRED}
    missing = [n for n in REQUIRED if not os.path.isfile(paths[n])]
    for name in REQUIRED:
        digest, nbytes = sha256_of(paths[name])
        summary["inputs"][name] = {"sha256": digest, "bytes": nbytes}
    if missing:
        summary["status"] = "error"
        summary["notes"].append("missing required files: %s" % ", ".join(missing))
        write_json(os.path.join(out, "summary.json"), summary)
        sys.stderr.write("missing: %s\n" % ", ".join(missing))
        return 1

    rng = random.Random(dig_int("perm-seed"))
    summary["selftest"] = self_test(rng)

    idmap, idx_skipped = load_forms_index(paths["forms-index.tsv"])
    summary["forms_index"] = {"entries": len(idmap), "skipped_rows": idx_skipped}
    csv_meta = load_records_csv(paths["records.csv"])
    forms_counts, empty_form_rows = forms_paragraph_counts(paths["forms.tsv"])

    # ----- pass over records.tsv: eligibility + census arrays + candidates ----- #
    drop = Counter()
    rows_total = 0
    records_cue = {cue: [] for cue in POSITION_CUES}  # per-record vals/lens
    unknown_dropped = Counter()                       # per-cue paragraphs dropped (unknown)
    reader_candidates = []
    prose_pool = []
    wanted_pins = set()

    with open(paths["records.tsv"], "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if not line.strip():
                continue
            rows_total += 1
            rec = parse_record_line(line)
            if rec is None:
                drop["malformed"] += 1
                continue
            if rec["pin"] != rec["family"]:
                drop["nonmain"] += 1
                continue
            meta = csv_meta.get(rec["pin"])
            if meta and meta["split"] and meta["split"] != rec["split"]:
                drop["split_mismatch"] += 1
                continue
            # forms.tsv count check (per paragraph) -> alignment guarantee
            fc = forms_counts.get(rec["pin"])
            if not fc:
                drop["missing_forms"] += 1
                continue
            ok = (len(fc) == rec["n"])
            if ok:
                for p in range(1, rec["n"] + 1):
                    if fc.get(p) != rec["lens"][p - 1]:
                        ok = False
                        break
            if not ok:
                drop["count_mismatch"] += 1
                continue

            lang = rec["lang"]
            panel = meta["panel"] if meta else "?"

            # per-cue vals/lens for the census
            for cue in POSITION_CUES:
                vals, lens = [], []
                for p in range(1, rec["n"] + 1):
                    base = rec["endings"][p - 2] if p >= 2 else 0
                    L = rec["lens"][p - 1]
                    gidx = cue_global_index(cue, base, L, rec["pin"], p)
                    v = value_at(rec["ids"], idmap, gidx)
                    if v is None:
                        unknown_dropped[cue] += 1
                        continue
                    vals.append(v)
                    lens.append(L)
                records_cue[cue].append({"pin": rec["pin"], "panel": panel,
                                         "lang": lang, "vals": vals, "lens": lens})

            # reader candidates: primary cue, value == length, reserved split
            if rec["split"] == READER_SPLIT:
                survivors = []
                for p in range(1, rec["n"] + 1):
                    base = rec["endings"][p - 2] if p >= 2 else 0
                    L = rec["lens"][p - 1]
                    gidx = cue_global_index(PRIMARY_CUE, base, L, rec["pin"], p)
                    v = value_at(rec["ids"], idmap, gidx)
                    if v is not None and (v == L if TOL == 0 else abs(v - L) <= TOL):
                        survivors.append((p, L, v))
                if len(survivors) >= MINRUN:
                    reader_candidates.append({"pin": rec["pin"], "lang": lang,
                                              "panel": panel, "survivors": survivors})
                    wanted_pins.add(rec["pin"])
            else:
                # prose anchor pool: a reserved (non reader-split) record,
                # first fully-known paragraph long enough, digest-gated to a small pool
                if len(prose_pool) < PROSE_POOL and (dig_int("prose", rec["pin"]) % 7 == 0):
                    for p in range(1, rec["n"] + 1):
                        base = rec["endings"][p - 2] if p >= 2 else 0
                        L = rec["lens"][p - 1]
                        if L < PROSE_MINLEN:
                            continue
                        abj = []
                        clean = True
                        for off in range(L):
                            v = value_at(rec["ids"], idmap, base + 1 + off)
                            if v is None:
                                clean = False
                                break
                            abj.append(v)
                        if clean:
                            prose_pool.append({"pin": rec["pin"], "para": p, "base": base,
                                               "length": L, "lang": lang, "abjad": abj})
                            wanted_pins.add(rec["pin"])
                            break

    summary["records"] = {"rows_total": rows_total, "drops": dict(drop),
                          "eligible": len(records_cue[PRIMARY_CUE])}
    summary["forms"] = {"empty_or_malformed_rows": empty_form_rows}
    summary["paragraphs"] = {"unknown_dropped_by_cue": dict(unknown_dropped)}

    # ----- census per cue, language and panel ----- #
    panels_seen = sorted(set(r["panel"] for r in records_cue[PRIMARY_CUE])) or ["?"]
    census = {}
    for cue in POSITION_CUES:
        recs = records_cue[cue]
        b = B_PERM if cue == PRIMARY_CUE else 0
        entry = {"all": census_for(recs, None, TOL, rng, b),
                 "by_lang": {}, "by_panel": {}}
        for lang in ("ar", "fa"):
            entry["by_lang"][lang] = census_for(recs, lang, TOL, rng, 0)
        for panel in panels_seen:
            sub = [r for r in recs if r["panel"] == panel]
            entry["by_panel"][panel] = census_for(sub, None, TOL, rng, 0)
        census[cue] = entry
    summary["census"] = census

    # ----- census.tsv: one row per record per cue ----- #
    with open(os.path.join(out, "census.tsv"), "w", encoding="utf-8") as fh:
        fh.write("pin\tpanel\tlang\tcue\tparagraphs_used\tH_observed\tE_independence\n")
        for cue in POSITION_CUES:
            for r in records_cue[cue]:
                H = observed_H(r["vals"], r["lens"], TOL)
                E = analytic_E(r["vals"], r["lens"])
                fh.write("%s\t%s\t%s\t%s\t%d\t%d\t%.4f\n" %
                         (r["pin"], r["panel"], r["lang"], cue, len(r["vals"]), H, E))

    # ----- reader packet (guarded) ----- #
    panels_map = {r["pin"]: r["panel"] for r in records_cue[PRIMARY_CUE]}
    packet_info = {"reader_split": READER_SPLIT, "candidates_found": len(reader_candidates),
                   "min_run": MINRUN, "prose_pool": len(prose_pool)}
    try:
        forms_tokens = forms_tokens_for(paths["forms.tsv"], wanted_pins)
        cards, key_map, coord_rows, tallies = build_packet(
            reader_candidates, prose_pool, forms_tokens, idmap, panels_map)
        with open(os.path.join(out, "cards.tsv"), "w", encoding="utf-8") as fh:
            fh.write("deck\tcard\tlang\ttext\n")
            for c in cards:
                fh.write("%s\t%d\t%s\t%s\n" % (c["deck"], c["card"], c["lang"], c["text"]))
        with open(os.path.join(out, "coordinates.tsv"), "w", encoding="utf-8") as fh:
            fh.write("card\tslot\tpin\tpanel\tlang\tparagraph\t"
                     "position_in_paragraph\tabjad\tparagraph_length\n")
            for r in coord_rows:
                fh.write("%d\t%d\t%s\t%s\t%s\t%d\t%d\t%s\t%d\n" %
                         (r["card"], r["slot"], r["pin"], r["panel"], r["lang"],
                          r["paragraph"], r["position_in_paragraph"],
                          "" if r["abjad"] is None else str(r["abjad"]),
                          r["paragraph_length"]))
        write_json(os.path.join(out, "key.json"), key_map)
        packet_info.update(tallies)
        packet_info["underpowered"] = tallies.get("by_lang") is None or \
            sum(1 for c in cards) == 0 or len(reader_candidates) < 12
    except Exception as exc:  # never lose the census to a packet hiccup
        packet_info["error"] = "%s: %s" % (type(exc).__name__, exc)
        packet_info["underpowered"] = True
        # still emit empty packet files so the output shape is predictable
        for name, header in (("cards.tsv", "deck\tcard\tlang\ttext\n"),
                             ("coordinates.tsv", "card\tslot\tpin\tpanel\tlang\t"
                              "paragraph\tposition_in_paragraph\tabjad\t"
                              "paragraph_length\n")):
            p = os.path.join(out, name)
            if not os.path.exists(p):
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(header)
        if not os.path.exists(os.path.join(out, "key.json")):
            write_json(os.path.join(out, "key.json"), {})
    summary["reader_packet"] = packet_info

    # ----- settings fingerprint ----- #
    summary["settings_fingerprint"] = dig_int(
        "settings", PRIMARY_CUE, TOL, MINRUN, READER_SPLIT, B_PERM, N_CAND,
        ",".join(POSITION_CUES))

    write_json(os.path.join(out, "summary.json"), summary)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
