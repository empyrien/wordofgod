#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test.py -- generator for the seam test (chunk-level reading recovery).

    python3 -B test.py RAW OUT

RAW is a directory holding records.csv, records.tsv, forms.tsv and forms-index.tsv
(formats as described in the study brief). OUT must be new or empty; it is filled with
the blind reader packet and its bookkeeping (see protocol.md).

This program only BUILDS the packet. It makes no linguistic judgement and claims no result.
Standard library only; no network, no subprocess, no imports from outside this study.
"""

import sys
import os
import json
import hashlib
import random
from collections import defaultdict

# --------------------------------------------------------------------------- #
# Parameters (documented in protocol.md). All selection is a deterministic
# function of the inputs and SALT; nothing is chosen because it reads well.
# --------------------------------------------------------------------------- #
SALT              = "seam-test/v1"
SPLIT             = "2"          # draw candidates/controls only from this split
LANGS             = ("ar", "fa") # processed separately; no card mixes languages
K                 = 4            # written words per chunk
M                 = 4            # chunks per candidate -> M-1 internal seams
CONT              = 2            # continuation chunks (withheld), -> CONT more seams
T_RARE            = 3            # max occurrences of a candidate chunk's k-gram (anti-formula)
N_CAND            = 32           # target candidates
MIN_CAND          = 24
MAX_CAND          = 40
N_PROSE           = 16           # intact-prose controls
N_TAIL            = 16           # single-seam graft controls
DECK_SIZE         = 8
ATTEST_ALL_SPLITS = False        # False: novelty judged within SPLIT (memory-safe, independence-clean)
                                 # True : corpus-wide (all main records; higher memory)

N_CAND = max(MIN_CAND, min(MAX_CAND, N_CAND))
W = 2 * K  # seam n-gram width


# --------------------------------------------------------------------------- #
# Deterministic digests
# --------------------------------------------------------------------------- #
def digest_int(s):
    """Stable 64-bit integer from a string (independent of PYTHONHASHSEED)."""
    return int.from_bytes(
        hashlib.blake2b((SALT + "|" + s).encode("utf-8"), digest_size=8).digest(), "big"
    )


def gram_fp(ids):
    """64-bit fingerprint of a tuple/list of integer ids (for n-gram attestation)."""
    key = ",".join(str(x) for x in ids).encode("ascii")
    return int.from_bytes(hashlib.blake2b(key, digest_size=8).digest(), "big")


def file_sha256(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
    except OSError:
        return None
    return h.hexdigest()


# --------------------------------------------------------------------------- #
# Input parsing
# --------------------------------------------------------------------------- #
def load_meta(path):
    """records.csv -> {pin: {panel, lang, split, unknown, family}}."""
    meta = {}
    with open(path, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split(",")
        idx = {name: i for i, name in enumerate(header)}
        need = ("pin", "family", "panel", "lang", "split", "unknown")
        for n in need:
            if n not in idx:
                raise SystemExit("records.csv missing column: %s" % n)
        for line in f:
            row = line.rstrip("\n").split(",")
            if len(row) < len(header):
                continue
            pin = row[idx["pin"]]
            meta[pin] = {
                "family": row[idx["family"]],
                "panel": row[idx["panel"]],
                "lang": row[idx["lang"]],
                "split": row[idx["split"]],
                "unknown": row[idx["unknown"]],
            }
    return meta


def load_known_ids(path):
    """forms-index.tsv -> set of known integer ids (first column)."""
    known = set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if not fields or fields[0] == "":
                continue
            try:
                known.add(int(fields[0]))
            except ValueError:
                continue
    return known


def scan_records_tsv(path, meta):
    """
    One pass over records.tsv. Builds per-language k-gram counts and the set of
    attested 2k-gram fingerprints (within paragraphs), and collects the draw pool
    (main records in SPLIT). Returns (draw, kcount, eight, stats).
    """
    draw = {}
    kcount = {L: {} for L in LANGS}
    eight = {L: set() for L in LANGS}
    stats = defaultdict(int)

    with open(path, encoding="utf-8") as f:
        for line in f:
            t = line.split()
            if len(t) < 6:
                continue
            pin, family, lang, split = t[0], t[1], t[2], t[3]
            if pin != family:
                stats["nonmain"] += 1
                continue
            stats["main"] += 1
            if lang not in LANGS:
                stats["main_other_lang"] += 1
                continue
            try:
                n = int(t[4])
                endings = [int(x) for x in t[5:5 + n]]
                total = int(t[5 + n])
                ids = [int(x) for x in t[6 + n:6 + n + total]]
            except (ValueError, IndexError):
                stats["malformed"] += 1
                continue
            if len(ids) != total or len(endings) != n or (endings and endings[-1] != total):
                stats["malformed"] += 1
                continue

            m = meta.get(pin)
            if m is not None and (m["split"] != split or m["lang"] != lang):
                stats["meta_mismatch"] += 1  # audit.md finding 3: files disagree -> drop
                continue

            in_scope = ATTEST_ALL_SPLITS or (split == SPLIT)
            if in_scope:
                kc = kcount[lang]
                eg = eight[lang]
                prev = 0
                for e in endings:
                    seg = ids[prev:e]
                    ln = len(seg)
                    for i in range(ln - K + 1):
                        fp = gram_fp(seg[i:i + K])
                        kc[fp] = kc.get(fp, 0) + 1
                    for i in range(ln - W + 1):
                        eg.add(gram_fp(seg[i:i + W]))
                    prev = e

            if split == SPLIT:
                panel = m["panel"] if m else "?"
                draw[pin] = {
                    "pin": pin,
                    "ids": ids,
                    "endings": endings,
                    "lang": lang,
                    "panel": panel,
                }
                stats["draw_" + lang] += 1
    return draw, kcount, eight, stats


def verify_forms(path, draw):
    """
    forms.tsv word counts vs records.tsv cumulative endings (audit.md finding 5).
    Returns (forms_ok set, mismatch_count). Only draw-pool pins are checked.
    """
    expected = {}
    for pin, rec in draw.items():
        diffs, prev = [], 0
        for e in rec["endings"]:
            diffs.append(e - prev)
            prev = e
        expected[pin] = diffs
    seen = defaultdict(dict)
    bad = set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 3:
                continue  # blank line / row with no tokens
            pin = fields[0]
            if pin not in draw:
                continue
            try:
                p = int(fields[1])
            except ValueError:
                bad.add(pin)
                continue
            seen[pin][p] = len(fields) - 2
    ok = set()
    mismatch = 0
    for pin in draw:
        if pin in bad:
            mismatch += 1
            continue
        good = True
        s = seen.get(pin, {})
        for idx, cnt in enumerate(expected[pin], start=1):
            if cnt == 0:
                continue
            if s.get(idx) != cnt:
                good = False
                break
        if good:
            ok.add(pin)
        else:
            mismatch += 1
    return ok, mismatch


def load_forms_for(path, pins):
    """Second pass: written forms for exactly the pins we use. {pin: {p: [words]}}."""
    out = {pin: {} for pin in pins}
    if not pins:
        return out
    with open(path, encoding="utf-8") as f:
        for line in f:
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 3:
                continue
            pin = fields[0]
            if pin not in out:
                continue
            try:
                p = int(fields[1])
            except ValueError:
                continue
            out[pin][p] = fields[2:]
    return out


# --------------------------------------------------------------------------- #
# Chunk / window selection (deterministic)
# --------------------------------------------------------------------------- #
def rep_chunk(rec, kc, known):
    """Digest-chosen rare, all-known k-window for a record. -> (p, off, ids_tuple) or None."""
    ids, endings = rec["ids"], rec["endings"]
    best, best_d = None, None
    prev = 0
    for pidx, e in enumerate(endings, start=1):
        seg = ids[prev:e]
        ln = len(seg)
        for o in range(ln - K + 1):
            w = seg[o:o + K]
            if any(x not in known for x in w):
                continue
            if kc.get(gram_fp(w), 0) > T_RARE:
                continue
            d = digest_int("rep|%s|%d|%d" % (rec["pin"], pidx, o))
            if best_d is None or d < best_d:
                best_d, best = d, (pidx, o, tuple(w))
        prev = e
    return best


def known_window(rec, length, known, tag):
    """Digest-chosen all-known window of a given length. -> (p, off, ids_tuple) or None."""
    ids, endings = rec["ids"], rec["endings"]
    best, best_d = None, None
    prev = 0
    for pidx, e in enumerate(endings, start=1):
        seg = ids[prev:e]
        ln = len(seg)
        for o in range(ln - length + 1):
            w = seg[o:o + length]
            if any(x not in known for x in w):
                continue
            d = digest_int("%s|%s|%d|%d" % (tag, rec["pin"], pidx, o))
            if best_d is None or d < best_d:
                best_d, best = d, (pidx, o, tuple(w))
        prev = e
    return best


def build_candidates(pins_with_rep, reps, eight_L, cap):
    """
    Walk pins in fixed order; each disjoint run of M records whose M-1 seams are all
    unattested becomes a candidate, in that order (never reordered to read better).
    A following CONT records with unattested bridge seams is the withheld continuation.
    """
    cands = []
    i = 0
    nrep = len(pins_with_rep)
    while len(cands) < cap and i + M <= nrep:
        group = pins_with_rep[i:i + M]
        chunks = [reps[p] for p in group]
        cid = [c[2] for c in chunks]
        if len(set(cid)) < M:
            i += 1
            continue
        if any(gram_fp(cid[j] + cid[j + 1]) in eight_L for j in range(M - 1)):
            i += 1
            continue
        i += M
        cont = None
        if i + CONT <= nrep:
            cg = pins_with_rep[i:i + CONT]
            cc = [reps[p] for p in cg]
            seq = cid + [c[2] for c in cc]
            distinct = len(set(seq)) == M + CONT
            seams_ok = all(
                gram_fp(seq[j] + seq[j + 1]) not in eight_L
                for j in range(M - 1, M - 1 + CONT)
            )
            if distinct and seams_ok:
                cont = list(zip(cg, cc))
                i += CONT
        cands.append((group, chunks, cont))
    return cands


# --------------------------------------------------------------------------- #
# Card text
# --------------------------------------------------------------------------- #
def slot_words(forms, pin, pidx, off, length):
    para = forms.get(pin, {}).get(pidx)
    if para is None or off + length > len(para):
        return None
    return para[off:off + length]


def join_words(ws):
    return " ".join(ws)


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main(argv):
    if len(argv) != 3:
        raise SystemExit("usage: python3 -B test.py RAW OUT")
    raw, out = argv[1], argv[2]

    f_csv = os.path.join(raw, "records.csv")
    f_tsv = os.path.join(raw, "records.tsv")
    f_forms = os.path.join(raw, "forms.tsv")
    f_index = os.path.join(raw, "forms-index.tsv")
    for p in (f_csv, f_tsv, f_forms, f_index):
        if not os.path.isfile(p):
            raise SystemExit("missing input: %s" % p)

    if os.path.exists(out):
        if os.path.isfile(out) or os.listdir(out):
            raise SystemExit("OUT must be a new or empty directory: %s" % out)
    else:
        os.makedirs(out)

    # ---- read inputs ----
    meta = load_meta(f_csv)
    known = load_known_ids(f_index)
    draw, kcount, eight, stats = scan_records_tsv(f_tsv, meta)
    forms_ok, forms_mismatch = verify_forms(f_forms, draw)

    # ---- per-language candidate build ----
    reps_by_lang = {}
    pins_by_lang = {}
    for L in LANGS:
        pins = sorted(
            (p for p, r in draw.items() if r["lang"] == L and p in forms_ok),
            key=lambda p: (digest_int("order|" + p), p),
        )
        reps = {}
        with_rep = []
        for p in pins:
            r = rep_chunk(draw[p], kcount[L], known)
            if r is not None:
                reps[p] = r
                with_rep.append(p)
        reps_by_lang[L] = reps
        pins_by_lang[L] = pins
        cands = build_candidates(with_rep, reps, eight[L], MAX_CAND)
        reps_by_lang[L + "#cands"] = cands

    # ---- choose a balanced final candidate set ----
    built = {L: reps_by_lang[L + "#cands"] for L in LANGS}
    total_possible = sum(len(built[L]) for L in LANGS)
    final_target = min(N_CAND, total_possible)
    underpowered = final_target < MIN_CAND

    chosen = []  # (lang, group, chunks, cont)
    idx = {L: 0 for L in LANGS}
    while len(chosen) < final_target:
        progressed = False
        for L in LANGS:
            if len(chosen) >= final_target:
                break
            if idx[L] < len(built[L]):
                g, ch, co = built[L][idx[L]]
                chosen.append((L, g, ch, co))
                idx[L] += 1
                progressed = True
        if not progressed:
            break

    used = set()
    for L, g, ch, co in chosen:
        used.update(g)
        if co:
            used.update(p for p, _ in co)

    # ---- controls from unused pins ----
    prose_items = []
    graft_items = []
    for L in LANGS:
        pins = pins_by_lang[L]
        reps = reps_by_lang[L]
        unused = [p for p in pins if p not in used]

        p_target = N_PROSE // len(LANGS)
        for p in unused:
            if len([x for x in prose_items if x[0] == L]) >= p_target:
                break
            w = known_window(draw[p], M * K, known, "prose")
            if w is not None:
                prose_items.append((L, p, w))
                used.add(p)

        unused2 = [p for p in pins if p not in used]
        t_target = N_TAIL // len(LANGS)
        j = 0
        while len([x for x in graft_items if x[0] == L]) < t_target and j < len(unused2):
            a = unused2[j]
            j += 1
            if a in used:
                continue
            wa = known_window(draw[a], (M - 1) * K, known, "graftA")
            if wa is None:
                continue
            a_tail = wa[2][-K:]
            pick = None
            for b in unused2[j:]:
                if b in used:
                    continue
                rb = reps.get(b)
                if rb is None:
                    continue
                if rb[2] == a_tail:
                    continue
                if gram_fp(tuple(a_tail) + rb[2]) in eight[L]:
                    continue
                pick = b
                break
            if pick is not None:
                graft_items.append((L, a, wa, pick, reps[pick]))
                used.add(a)
                used.add(pick)

    # ---- assemble items (need written forms for used pins only) ----
    needed = set()
    for L, g, ch, co in chosen:
        needed.update(g)
        if co:
            needed.update(p for p, _ in co)
    for L, p, w in prose_items:
        needed.add(p)
    for L, a, wa, b, rb in graft_items:
        needed.add(a)
        needed.add(b)
    forms = load_forms_for(f_forms, needed)

    items = []          # dicts with iid, lang, arm, parent, slots, seams
    coords = []         # geometry rows (no text)
    withheld = {}       # cento_iid -> continuation (words live only here)
    counter = [0]

    def new_iid():
        counter[0] += 1
        return "IT%04d" % counter[0]

    # ids for a slot (from the records.tsv stream) -> used for coordinate k-gram counts
    def slot_ids(pin, pidx, off, length):
        rec = draw[pin]
        prev = 0 if pidx == 1 else rec["endings"][pidx - 2]
        seg = rec["ids"][prev:rec["endings"][pidx - 1]]
        return tuple(seg[off:off + length])

    def record_coords(iid, arm, lang, slots, role="slot"):
        for s_i, (pin, pidx, off, length) in enumerate(slots):
            fp_count = "-"
            if length == K:
                fp_count = kcount[lang].get(gram_fp(slot_ids(pin, pidx, off, length)), "-")
            coords.append({
                "internal_id": iid,
                "role": role,
                "arm": arm,
                "slot": s_i,
                "pin": pin,
                "panel": draw[pin]["panel"],
                "lang": lang,
                "paragraph": pidx,
                "start_word": off + 1,
                "length": length,
                "kgram_count": fp_count,
            })

    # candidates + reorder + scramble
    for L, g, ch, co in chosen:
        cento_iid = new_iid()
        slots = [(g[s], ch[s][0], ch[s][1], K) for s in range(M)]
        words = []
        ok = True
        for (pin, pidx, off, length) in slots:
            sw = slot_words(forms, pin, pidx, off, length)
            if sw is None:
                ok = False
                break
            words.extend(sw)
        if not ok:
            counter[0] -= 1  # roll back iid, skip this candidate
            continue
        seams = [K * (i + 1) for i in range(M - 1)]
        items.append({
            "iid": cento_iid, "lang": L, "arm": "cento", "parent": cento_iid,
            "slots": slots, "text": join_words(words), "seams": seams,
            "source_pins": list(g),
        })
        record_coords(cento_iid, "cento", L, slots)

        # reorder: same chunks, reversed order (a derangement for M=4)
        rslots = list(reversed(slots))
        rwords = []
        for (pin, pidx, off, length) in rslots:
            rwords.extend(slot_words(forms, pin, pidx, off, length))
        r_iid = new_iid()
        items.append({
            "iid": r_iid, "lang": L, "arm": "reorder", "parent": cento_iid,
            "slots": rslots, "text": join_words(rwords), "seams": seams,
            "source_pins": [p for p, _, _, _ in rslots],
        })
        record_coords(r_iid, "reorder", L, rslots)

        # scramble: candidate words shuffled individually (reproducible from the parent)
        scramble_seed = digest_int("scramble|" + cento_iid)
        s_words = list(words)
        random.Random(scramble_seed).shuffle(s_words)
        s_iid = new_iid()
        items.append({
            "iid": s_iid, "lang": L, "arm": "scramble", "parent": cento_iid,
            "slots": slots, "text": join_words(s_words), "seams": [],
            "source_pins": list(g), "scramble_seed": scramble_seed,
        })
        # scramble geometry == cento geometry; recorded once under cento

        # continuation (withheld, separate file)
        if co:
            cwords, cslots, cok = [], [], True
            for pin, chunk in co:
                pidx, off = chunk[0], chunk[1]
                sw = slot_words(forms, pin, pidx, off, K)
                if sw is None:
                    cok = False
                    break
                cwords.extend(sw)
                cslots.append((pin, pidx, off, K))
            if cok:
                withheld[cento_iid] = {
                    "lang": L,
                    "bridge_after_word": M * K,
                    "continuation_text": join_words(cwords),
                    "continuation_coords": [
                        {"pin": p, "paragraph": pi, "start_word": o + 1, "length": ln}
                        for (p, pi, o, ln) in cslots
                    ],
                    "source_pins": [p for p, _ in co],
                }
                record_coords(cento_iid, "continuation", L, cslots, role="continuation")

    # prose controls
    for L, p, w in prose_items:
        pidx, off = w[0], w[1]
        sw = slot_words(forms, p, pidx, off, M * K)
        if sw is None:
            continue
        iid = new_iid()
        slots = [(p, pidx, off, M * K)]
        items.append({
            "iid": iid, "lang": L, "arm": "prose", "parent": iid,
            "slots": slots, "text": join_words(sw), "seams": [], "source_pins": [p],
        })
        record_coords(iid, "prose", L, slots)

    # graft controls (one seam)
    for L, a, wa, b, rb in graft_items:
        a_pidx, a_off = wa[0], wa[1]
        host = slot_words(forms, a, a_pidx, a_off, (M - 1) * K)
        graft = slot_words(forms, b, rb[0], rb[1], K)
        if host is None or graft is None:
            continue
        iid = new_iid()
        slots = [(a, a_pidx, a_off, (M - 1) * K), (b, rb[0], rb[1], K)]
        items.append({
            "iid": iid, "lang": L, "arm": "graft", "parent": iid,
            "slots": slots, "text": join_words(host + graft),
            "seams": [(M - 1) * K], "source_pins": [a, b],
        })
        record_coords(iid, "graft", L, slots)

    # ---- collapse identical card texts, carry all roles ----
    cards = {}  # text -> {lang, members:[...]}
    for it in items:
        c = cards.get(it["text"])
        if c is None:
            c = {"text": it["text"], "lang": it["lang"], "members": []}
            cards[it["text"]] = c
        member = {
            "iid": it["iid"], "arm": it["arm"], "parent": it["parent"],
            "seams": it["seams"], "source_pins": it["source_pins"],
        }
        if "scramble_seed" in it:
            member["scramble_seed"] = it["scramble_seed"]
        c["members"].append(member)
    card_list = list(cards.values())

    # ---- decks (language-pure; siblings kept apart) ----
    for L in LANGS:
        lcards = [c for c in card_list if c["lang"] == L]
        order = sorted(lcards, key=lambda c: digest_int("deck|" + c["text"]))
        ndeck = max(1, (len(order) + DECK_SIZE - 1) // DECK_SIZE)
        members = [[] for _ in range(ndeck)]
        sibs = [set() for _ in range(ndeck)]
        for c in order:
            csibs = set(mm["parent"] for mm in c["members"])
            prefs = sorted(range(ndeck), key=lambda d: (len(members[d]), d))
            placed = False
            for d in prefs:
                if len(members[d]) >= DECK_SIZE:
                    continue
                if sibs[d] & csibs:
                    continue
                members[d].append(c); sibs[d] |= csibs; c["deck"] = L + "-%02d" % (d + 1); placed = True
                break
            if not placed:
                for d in prefs:
                    if len(members[d]) < DECK_SIZE:
                        members[d].append(c); sibs[d] |= csibs; c["deck"] = L + "-%02d" % (d + 1); placed = True
                        break
            if not placed:
                members[-1].append(c); c["deck"] = L + "-%02d" % ndeck

    # ---- opaque numbers after a global shuffle ----
    shuffled = sorted(card_list, key=lambda c: digest_int("number|" + c["text"]))
    for i, c in enumerate(shuffled, start=1):
        c["card"] = "C%04d" % i

    # ---- write outputs ----
    # cards.tsv  (reader packet: no roles, no sources, no continuation)
    with open(os.path.join(out, "cards.tsv"), "w", encoding="utf-8") as fh:
        fh.write("deck\tcard\tlang\ttext\n")
        for c in sorted(shuffled, key=lambda c: (c["deck"], c["card"])):
            fh.write("%s\t%s\t%s\t%s\n" % (c["deck"], c["card"], c["lang"], c["text"]))

    # coordinates.tsv  (geometry only; no words)
    with open(os.path.join(out, "coordinates.tsv"), "w", encoding="utf-8") as fh:
        cols = ["internal_id", "role", "arm", "slot", "pin", "panel", "lang",
                "paragraph", "start_word", "length", "kgram_count"]
        fh.write("\t".join(cols) + "\n")
        for r in coords:
            fh.write("\t".join(str(r[c]) for c in cols) + "\n")

    # key.json  (private: card -> roles, sources, seams, deck)
    key = {}
    for c in shuffled:
        key[c["card"]] = {
            "deck": c["deck"],
            "lang": c["lang"],
            "members": c["members"],
            "has_continuation": any(mm["parent"] in withheld for mm in c["members"]),
        }
    with open(os.path.join(out, "key.json"), "w", encoding="utf-8") as fh:
        json.dump(key, fh, ensure_ascii=False, indent=1, sort_keys=True)

    # withheld.json  (continuation text lives ONLY here)
    with open(os.path.join(out, "withheld.json"), "w", encoding="utf-8") as fh:
        json.dump(withheld, fh, ensure_ascii=False, indent=1, sort_keys=True)

    # summary.json  (counts and provenance; no per-card answers)
    arm_counts = defaultdict(int)
    for it in items:
        arm_counts[it["arm"]] += 1
    lang_cand = defaultdict(int)
    for L, g, ch, co in chosen:
        lang_cand[L] += 1
    settings = {
        "SALT": SALT, "SPLIT": SPLIT, "LANGS": list(LANGS), "K": K, "M": M,
        "CONT": CONT, "T_RARE": T_RARE, "N_CAND": N_CAND, "N_PROSE": N_PROSE,
        "N_TAIL": N_TAIL, "DECK_SIZE": DECK_SIZE,
        "ATTEST_ALL_SPLITS": ATTEST_ALL_SPLITS,
    }
    fingerprint = hashlib.sha256(
        json.dumps(settings, sort_keys=True).encode("utf-8")
    ).hexdigest()
    summary = {
        "note": "Generated packet only; no linguistic judgement is made here. See protocol.md.",
        "settings": settings,
        "settings_fingerprint": fingerprint,
        "inputs_sha256": {
            "records.csv": file_sha256(f_csv),
            "records.tsv": file_sha256(f_tsv),
            "forms.tsv": file_sha256(f_forms),
            "forms-index.tsv": file_sha256(f_index),
        },
        "corpus": {
            "known_types": len(known),
            "main_records_seen": stats.get("main", 0),
            "main_other_lang": stats.get("main_other_lang", 0),
            "malformed_dropped": stats.get("malformed", 0),
            "file_meta_mismatch_dropped": stats.get("meta_mismatch", 0),
            "draw_pool": {L: stats.get("draw_" + L, 0) for L in LANGS},
            "draw_pool_forms_ok": len(forms_ok),
            "draw_pool_forms_mismatch": forms_mismatch,
            "attested_2gram_fingerprints": {L: len(eight[L]) for L in LANGS},
        },
        "built": {
            "candidates_possible": total_possible,
            "candidates_chosen": len(chosen),
            "candidates_by_lang": dict(lang_cand),
            "continuations_available": len(withheld),
            "arm_counts": dict(arm_counts),
            "unique_cards": len(card_list),
            "underpowered": underpowered,
        },
    }
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1, sort_keys=True)

    # ---- concise report to stdout ----
    print("seam-test generator: packet written to", out)
    print("  draw pool (split %s):" % SPLIT,
          ", ".join("%s=%d" % (L, stats.get("draw_" + L, 0)) for L in LANGS),
          "| forms_ok=%d mismatch=%d" % (len(forms_ok), forms_mismatch))
    print("  candidates chosen: %d (possible %d)%s"
          % (len(chosen), total_possible, "  [UNDERPOWERED]" if underpowered else ""))
    print("  continuations available:", len(withheld))
    print("  arm counts:", dict(arm_counts), "| unique cards:", len(card_list))
    print("  no linguistic result is produced or claimed here.")


if __name__ == "__main__":
    main(sys.argv)
