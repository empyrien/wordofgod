#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
stream.py  --  Address-alternation as a boundary indicator in separated invocations.

Usage (as the supplied runner calls it):

    python3 -B stream.py RAW OUT

RAW is a directory containing records.csv, records.tsv and forms-index.tsv.
OUT is a directory; it is created if absent.

The design is frozen in boundaries.md. This script computes the rule; it does not
decide anything from the data in advance, and it reports no result that is not a direct
count or the single pre-specified sign test. It reads no words of the texts and writes
none: OUT/units.tsv holds coordinates only.

Python 3.9 standard library only. No network, no subprocess, no imports from outside
this study.
"""

import sys
import os
import json
import math
import time
from collections import Counter, defaultdict

try:
    import resource  # POSIX; used only to report peak memory.
except Exception:  # pragma: no cover
    resource = None


# --------------------------------------------------------------------------- #
# Frozen settings (chosen a priori; see boundaries.md).                         #
# --------------------------------------------------------------------------- #

K_MIN_UNITS = 4          # a litany needs at least this many separated invocations
PREFIX_CAP = 6           # at most this many shared leading tokens are stripped as formula
DEV_SPLITS = frozenset((0, 2, 4))     # described only
HELD_SPLITS = frozenset((1, 3))       # the confirmatory sign test is read here
BUDGET_S = 300.0         # stop, writing nothing, if CPU time passes this
MIN_ROW = 20             # aggregate rows from fewer families than this are flagged


# --------------------------------------------------------------------------- #
# Normalization (explicit; applied identically to corpus forms and to markers). #
# --------------------------------------------------------------------------- #

# Combining marks and joiners to delete.
_DELETE = set()
for _cp in range(0x0610, 0x061B):      # Arabic honorific signs
    _DELETE.add(_cp)
for _cp in range(0x064B, 0x0660):      # tanwin, harakat, sukun, shadda, Qur'anic marks
    _DELETE.add(_cp)
_DELETE.update({0x0640,            # tatwil
                0x0670,            # superscript alef
                0x0621,            # hamza on the line
                0x200C, 0x200D,    # ZWNJ / ZWJ
                0x200E, 0x200F,    # bidi marks
                0xFEFF})           # BOM

# Letter folds.
_MAP = {
    0x0623: 0x0627, 0x0625: 0x0627, 0x0622: 0x0627, 0x0671: 0x0627,  # hamza/madda alef -> alef
    0x0624: 0x0648,            # waw-hamza -> waw
    0x0626: 0x064A,            # ya-hamza  -> ya
    0x0649: 0x064A,            # alef maqsura -> ya
    0x0629: 0x0647,            # ta marbuta -> ha
    0x06CC: 0x064A,            # Persian yeh -> Arabic ya
    0x06A9: 0x0643,            # Persian keheh -> Arabic kaf
    0x064A: 0x064A,
}

_TRANS = {}
for _cp in _DELETE:
    _TRANS[_cp] = None
for _src, _dst in _MAP.items():
    _TRANS[_src] = _dst


def normalize(word):
    """Fold a token to the canonical form used for marker matching."""
    return word.translate(_TRANS)


# --------------------------------------------------------------------------- #
# Address markers (closed class; high precision). See the table in             #
# boundaries.md. Person codes: 1 = supplicant, 2 = direct address, 3 = spoken  #
# of. Each raw string is normalized at load so it matches folded corpus forms. #
# --------------------------------------------------------------------------- #

_AR_RAW = {
    2: [  # direct address to the One addressed (second person)
        "يا", "اللهم", "أنت", "أنتم", "إياك", "إياكم",
        "لك", "لكم", "بك", "بكم", "منك", "منكم", "عنك", "عنكم",
        "إليك", "إليكم", "عليك", "عليكم", "فيك", "فيكم",
        "لديك", "عندك", "عندكم", "معك", "معكم", "حولك",
    ],
    3: [  # the one spoken of (third person)
        "هو", "هي", "هم", "هن",
        "له", "لها", "لهم", "لهن", "لهما",
        "به", "بها", "بهم", "بهن",
        "منه", "منها", "منهم", "عنه", "عنها", "عنهم",
        "إليه", "إليها", "إليهم", "عليه", "عليها", "عليهم", "عليهما",
        "فيه", "فيها", "فيهم", "لديه", "عنده", "عندها", "عندهم",
        "معه", "معها", "معهم", "حوله",
    ],
    1: [  # the supplicant (first person); ambiguous علي / الي deliberately omitted
        "أنا", "نحن", "لي", "لنا", "بي", "بنا",
        "مني", "منا", "عني", "عنا", "معي", "معنا", "عندي", "عندنا", "فينا",
    ],
}

_FA_RAW = {
    2: ["تو", "شما", "ای"],
    3: ["او", "وی", "ایشان"],
    1: ["من", "ما", "مرا"],
}


def _build_marker_table(raw):
    table = {}
    for person, words in raw.items():
        for w in words:
            table[normalize(w)] = person
    return table


AR_MARKERS = _build_marker_table(_AR_RAW)
FA_MARKERS = _build_marker_table(_FA_RAW)


# --------------------------------------------------------------------------- #
# Core per-record computation.                                                 #
# --------------------------------------------------------------------------- #

def compute_stats(unit_persons):
    """
    unit_persons: list of per-unit lists of labelled person codes (nonzero), in order.
    Returns (a, m, s_in, w_in):
      w_in/s_in  adjacent labelled pairs within a unit / of which switch person
      m/a        consecutive unit pairs both labelled / of which switch across the seam
    """
    s_in = 0
    w_in = 0
    for lab in unit_persons:
        for j in range(1, len(lab)):
            w_in += 1
            if lab[j] != lab[j - 1]:
                s_in += 1
    a = 0
    m = 0
    for i in range(1, len(unit_persons)):
        prev = unit_persons[i - 1]
        cur = unit_persons[i]
        if prev and cur:
            m += 1
            if cur[0] != prev[-1]:
                a += 1
    return a, m, s_in, w_in


def process_record(ids, endings, markers):
    """
    Identify the litany units of one record and score them.
    ids: list[int] token ids of the whole record, in order.
    endings: list[int] cumulative word counts, one per paragraph (last == len(ids)).
    markers: id->person dict is NOT used; markers is a function id->person via form.
    Returns None if the record is not a litany, else a dict of units and stats.
    """
    # paragraph slices [start, end) over ids, 0-based
    paras = []
    prev = 0
    for end in endings:
        paras.append((prev, end))
        prev = end

    # opening bigram of each paragraph (by id); None if shorter than two tokens
    keys = []
    for (s, e) in paras:
        keys.append((ids[s], ids[s + 1]) if e - s >= 2 else None)

    cnt = Counter(k for k in keys if k is not None)
    if not cnt:
        return None
    best_key, best_c = cnt.most_common(1)[0]
    if best_c < K_MIN_UNITS:
        return None

    unit_pidx = [i for i, k in enumerate(keys) if k == best_key]
    unit_slices = [paras[i] for i in unit_pidx]

    # longest leading run of ids shared by every unit, capped
    minlen = min(e - s for (s, e) in unit_slices)
    cap = min(PREFIX_CAP, minlen)
    pref = 0
    for j in range(cap):
        col = set(ids[s + j] for (s, e) in unit_slices)
        if len(col) == 1:
            pref += 1
        else:
            break
    # by construction the shared opening bigram guarantees pref >= 2

    units = []
    unit_persons = []
    for pidx, (s, e) in zip(unit_pidx, unit_slices):
        cs = s + pref
        persons = [markers.get(cid, 0) for cid in ids[cs:e]]
        labeled = [p for p in persons if p != 0]
        unit_persons.append(labeled)
        c2 = sum(1 for p in persons if p == 2)
        c3 = sum(1 for p in persons if p == 3)
        c1 = sum(1 for p in persons if p == 1)
        if labeled:
            # majority person; ties resolved 2 > 3 > 1 (deterministic)
            counts = {2: c2, 3: c3, 1: c1}
            mode = max((2, 3, 1), key=lambda p: (counts[p], -p))
        else:
            mode = 0
        units.append({
            "pidx": pidx,                 # 0-based paragraph index
            "content_start_word": pref + 1,   # 1-based within paragraph
            "content_end_word": e - s,        # 1-based within paragraph (inclusive)
            "n_labeled": len(labeled),
            "person_mode": mode,
            "c1": c1, "c2": c2, "c3": c3,
        })

    a, m, s_in, w_in = compute_stats(unit_persons)
    return {"units": units, "a": a, "m": m, "s_in": s_in, "w_in": w_in}


# --------------------------------------------------------------------------- #
# Exact two-sided sign test (log space, no underflow).                         #
# --------------------------------------------------------------------------- #

def sign_test_two_sided(pos, neg):
    n = pos + neg
    if n == 0:
        return 1.0
    k = min(pos, neg)
    ln_half = math.log(0.5)
    # log sum_{i=0..k} C(n,i) + n*ln(0.5)
    terms = []
    for i in range(0, k + 1):
        log_c = math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
        terms.append(log_c + n * ln_half)
    mx = max(terms)
    log_tail = mx + math.log(sum(math.exp(t - mx) for t in terms))
    p = 2.0 * math.exp(log_tail)
    return p if p < 1.0 else 1.0


# --------------------------------------------------------------------------- #
# Hand-worked examples (run before any data is touched).                       #
# --------------------------------------------------------------------------- #

def self_check():
    # normalization folds marks and seats
    assert normalize("أَنْتَ") == normalize("انت"), "normalize anta"
    assert normalize("إِلَيْكَ") == normalize("اليك"), "normalize ilayka"
    assert normalize("عَلَيْهِ") == normalize("عليه"), "normalize alayhi"
    assert normalize("رَبَّنَا") == normalize("ربنا"), "normalize rabbana"

    # markers resolve to the right person; non-markers stay unlabelled
    assert AR_MARKERS.get(normalize("إليك")) == 2
    assert AR_MARKERS.get(normalize("عليه")) == 3
    assert AR_MARKERS.get(normalize("لنا")) == 1
    assert AR_MARKERS.get(normalize("رب")) is None
    # Arabic "من" is not a person marker; Persian "من" is first person
    assert AR_MARKERS.get(normalize("من")) is None
    assert FA_MARKERS.get(normalize("من")) == 1

    # statistic on a hand sequence:
    #   units [2,2,3] [2,3,3] [3,3,2]
    #   within: (2,2)no (2,3)yes | (2,3)yes (3,3)no | (3,3)no (3,2)yes  -> s_in=3 w_in=6
    #   seams:  3->2 switch ; 3->3 same                                 -> a=1  m=2
    a, m, s_in, w_in = compute_stats([[2, 2, 3], [2, 3, 3], [3, 3, 2]])
    assert (a, m, s_in, w_in) == (1, 2, 3, 6), (a, m, s_in, w_in)

    # a litany whose units are each one voice and alternate: seams all switch,
    # interior never switches -> a/m = 1, d = 0
    a, m, s_in, w_in = compute_stats([[2, 2], [3, 3], [2, 2], [3, 3]])
    assert (a, m, s_in, w_in) == (3, 3, 0, 4), (a, m, s_in, w_in)

    # sign test sanity: symmetric -> ~1; lopsided -> small
    assert abs(sign_test_two_sided(5, 5) - 1.0) < 1e-9
    assert sign_test_two_sided(10, 0) < 0.01

    # process_record end to end on a tiny synthetic record.
    # ids chosen so that paragraphs share opening bigram (9, 9) = the "formula".
    # markers: id 2 -> person2, id 3 -> person3; formula ids 9 unlabelled.
    fake = {9: 0, 2: 2, 3: 3}
    ids = [9, 9, 2, 2,   9, 9, 3, 3,   9, 9, 2, 2,   9, 9, 3, 3]
    endings = [4, 8, 12, 16]
    res = process_record(ids, endings, fake)
    assert res is not None
    assert res["m"] == 3 and res["a"] == 3, res          # every seam switches
    assert res["s_in"] == 0 and res["w_in"] == 4, res    # no interior switch
    assert len(res["units"]) == 4
    assert res["units"][0]["content_start_word"] == 3    # two-token formula stripped
    assert res["units"][0]["person_mode"] == 2
    return True


# --------------------------------------------------------------------------- #
# I/O and main.                                                                #
# --------------------------------------------------------------------------- #

def die(msg, code=1):
    sys.stderr.write("stream.py: " + msg + "\n")
    sys.exit(code)


def load_panels(raw_dir):
    """pin -> panel, from records.csv."""
    import csv
    path = os.path.join(raw_dir, "records.csv")
    if not os.path.exists(path):
        die("missing records.csv in RAW")
    panels = {}
    with open(path, "r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            pin = (row.get("pin") or "").strip()
            if pin:
                panels[pin] = (row.get("panel") or "").strip()
    return panels


def load_markers_by_id(raw_dir):
    """
    forms-index.tsv: integer_id TAB abjad_value TAB normalized_word.
    Build two sparse dicts id->person, one per language table.
    """
    path = os.path.join(raw_dir, "forms-index.tsv")
    if not os.path.exists(path):
        die("missing forms-index.tsv in RAW")
    ar = {}
    fa = {}
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            try:
                tid = int(parts[0])
            except ValueError:
                continue
            form = normalize(parts[2])
            p = AR_MARKERS.get(form)
            if p is not None:
                ar[tid] = p
            p = FA_MARKERS.get(form)
            if p is not None:
                fa[tid] = p
    return ar, fa


def splitgroup(split):
    if split in HELD_SPLITS:
        return "held"
    if split in DEV_SPLITS:
        return "dev"
    return "other"


def main():
    t0 = time.process_time()
    argv = sys.argv[1:]
    if len(argv) != 2:
        die("usage: python3 -B stream.py RAW OUT", 2)
    raw_dir, out_dir = argv[0], argv[1]

    # 1. examples before data
    try:
        self_check()
    except AssertionError as exc:
        die("self-check failed: %s" % (exc,), 3)

    if not os.path.isdir(raw_dir):
        die("RAW is not a directory: %s" % raw_dir)
    os.makedirs(out_dir, exist_ok=True)

    panels = load_panels(raw_dir)
    ar_by_id, fa_by_id = load_markers_by_id(raw_dir)

    if time.process_time() - t0 > BUDGET_S:
        die("time budget passed during load; nothing written", 4)

    rec_path = os.path.join(raw_dir, "records.tsv")
    if not os.path.exists(rec_path):
        die("missing records.tsv in RAW")

    # census counters
    census = {
        "records_seen": 0,
        "records_malformed": 0,
        "litanies": 0,
        "units": 0,
        "labeled_words": 0,
        "by_panel_lang": defaultdict(lambda: {"records": 0, "litanies": 0,
                                              "units": 0, "labeled": 0}),
    }

    # per-family aggregation; split is constant within a family
    fam = {}  # family -> dict

    units_path = os.path.join(out_dir, "units.tsv")
    uf = open(units_path, "w", encoding="utf-8")
    uf.write("\t".join([
        "pin", "family", "panel", "lang", "split", "splitgroup",
        "unit_index", "paragraph", "content_start_word", "content_end_word",
        "n_labeled", "person_mode", "person1", "person2", "person3",
    ]) + "\n")

    processed = 0
    with open(rec_path, "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            processed += 1
            if (processed & 0x3FFF) == 0:  # every 16384 records
                if time.process_time() - t0 > BUDGET_S:
                    uf.close()
                    die("time budget passed during scan; partial units.tsv only", 4)

            tok = line.split()
            if len(tok) < 6:
                census["records_malformed"] += 1
                continue
            pin = tok[0]
            family = tok[1]
            lang = tok[2]
            try:
                split = int(tok[3])
                n_par = int(tok[4])
            except ValueError:
                census["records_malformed"] += 1
                continue
            base = 5
            if len(tok) < base + n_par + 1:
                census["records_malformed"] += 1
                continue
            try:
                endings = [int(x) for x in tok[base:base + n_par]]
                total = int(tok[base + n_par])
            except ValueError:
                census["records_malformed"] += 1
                continue
            id_start = base + n_par + 1
            ids_tok = tok[id_start:id_start + total]
            if len(ids_tok) != total or (endings and endings[-1] != total):
                census["records_malformed"] += 1
                continue
            try:
                ids = [int(x) for x in ids_tok]
            except ValueError:
                census["records_malformed"] += 1
                continue

            census["records_seen"] += 1
            panel = panels.get(pin, "")
            key = (panel, lang)
            census["by_panel_lang"][key]["records"] += 1

            markers = fa_by_id if lang == "fa" else ar_by_id
            res = process_record(ids, endings, markers)
            if res is None:
                continue

            census["litanies"] += 1
            census["units"] += len(res["units"])
            census["by_panel_lang"][key]["litanies"] += 1
            census["by_panel_lang"][key]["units"] += len(res["units"])
            sg = splitgroup(split)

            n_lab_here = 0
            for ui, u in enumerate(res["units"], start=1):
                n_lab_here += u["n_labeled"]
                uf.write("\t".join(str(v) for v in [
                    pin, family, panel, lang, split, sg,
                    ui, u["pidx"] + 1, u["content_start_word"], u["content_end_word"],
                    u["n_labeled"], u["person_mode"], u["c1"], u["c2"], u["c3"],
                ]) + "\n")
            census["labeled_words"] += n_lab_here
            census["by_panel_lang"][key]["labeled"] += n_lab_here

            # family aggregation: keep representative = max m, tie by smallest pin
            rec = {
                "pin": pin, "panel": panel, "lang": lang, "split": split,
                "a": res["a"], "m": res["m"], "s_in": res["s_in"], "w_in": res["w_in"],
            }
            f = fam.get(family)
            if f is None:
                fam[family] = {
                    "panel": panel, "lang": lang, "split": split,
                    "rep": rec,
                    "pool_a": res["a"], "pool_m": res["m"],
                    "pool_s": res["s_in"], "pool_w": res["w_in"],
                    "n_records": 1,
                }
            else:
                f["pool_a"] += res["a"]; f["pool_m"] += res["m"]
                f["pool_s"] += res["s_in"]; f["pool_w"] += res["w_in"]
                f["n_records"] += 1
                old = f["rep"]
                if (rec["m"] > old["m"]) or (rec["m"] == old["m"] and pin < old["pin"]):
                    f["rep"] = rec
                    f["panel"] = rec["panel"]
                    f["lang"] = rec["lang"]
                    f["split"] = rec["split"]

    uf.close()

    # --------------------------------------------------------------------- #
    # Aggregate and the one pre-specified test.                             #
    # --------------------------------------------------------------------- #

    def family_signed(f):
        r = f["rep"]
        if r["m"] > 0 and r["w_in"] > 0:
            return (r["a"] / r["m"]) - (r["s_in"] / r["w_in"])
        return None

    def summarize(selector):
        pos = neg = zero = 0
        diffs = []
        pa = pm = ps = pw = 0
        n_fam = 0
        for f in fam.values():
            if not selector(f):
                continue
            n_fam += 1
            r = f["rep"]            # one record per family for pooled rates too
            pa += r["a"]; pm += r["m"]
            ps += r["s_in"]; pw += r["w_in"]
            d = family_signed(f)
            if d is None:
                continue
            diffs.append(d)
            if d > 0:
                pos += 1
            elif d < 0:
                neg += 1
            else:
                zero += 1
        out = {
            "families": n_fam,
            "families_scored": pos + neg + zero,
            "pos": pos, "neg": neg, "zero": zero,
            "boundary_rate": (pa / pm) if pm else None,
            "within_rate": (ps / pw) if pw else None,
            "mean_signed_diff": (sum(diffs) / len(diffs)) if diffs else None,
            "pooled": {"a": pa, "m": pm, "s_in": ps, "w_in": pw},
            "small_row": (n_fam < MIN_ROW),
        }
        return out

    report = {}
    # descriptive breakdowns by panel x lang x splitgroup
    report["by_panel_lang_splitgroup"] = {}
    panel_set = sorted({f["panel"] for f in fam.values()})
    lang_set = sorted({f["lang"] for f in fam.values()})
    for panel in panel_set:
        for lang in lang_set:
            for sg in ("dev", "held", "other"):
                sel = (lambda p, l, g: (lambda f: f["panel"] == p and f["lang"] == l
                                        and splitgroup(f["split"]) == g))(panel, lang, sg)
                s = summarize(sel)
                if s["families"]:
                    report["by_panel_lang_splitgroup"]["%s/%s/%s" % (panel, lang, sg)] = s

    # the pre-specified confirmatory test: Arabic, held splits, sign test
    def primary_selector(f):
        return f["lang"] == "ar" and f["split"] in HELD_SPLITS

    primary = summarize(primary_selector)
    primary["test"] = "exact two-sided sign test of sign(a/m - d), one value per family"
    primary["p_value"] = sign_test_two_sided(primary["pos"], primary["neg"])
    report["primary_test_arabic_held"] = primary

    # descriptive companion on development splits (not a test)
    def dev_selector(f):
        return f["lang"] == "ar" and f["split"] in DEV_SPLITS
    report["descriptive_arabic_dev"] = summarize(dev_selector)

    # --------------------------------------------------------------------- #
    # Write boundaries.json.                                                 #
    # --------------------------------------------------------------------- #

    peak_kb = None
    if resource is not None:
        try:
            ru = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            # Linux reports kB, macOS reports bytes; record raw with a note.
            peak_kb = ru
        except Exception:
            peak_kb = None

    bpl = {}
    for (panel, lang), v in census["by_panel_lang"].items():
        bpl["%s/%s" % (panel, lang)] = v

    settings = {
        "K_MIN_UNITS": K_MIN_UNITS,
        "PREFIX_CAP": PREFIX_CAP,
        "dev_splits": sorted(DEV_SPLITS),
        "held_splits": sorted(HELD_SPLITS),
        "min_row_families": MIN_ROW,
        "normalization": ("delete harakat/tanwin/shadda/sukun/Quranic-marks, tatwil, "
                          "superscript-alef, hamza-on-line, ZWNJ/ZWJ/bidi/BOM; "
                          "fold hamza/madda-alef->alef, waw-hamza->waw, ya-hamza->ya, "
                          "alef-maqsura->ya, ta-marbuta->ha, Persian yeh->ya, keheh->kaf"),
        "arabic_markers": {str(p): sorted([w for w, q in AR_MARKERS.items() if q == p])
                           for p in (1, 2, 3)},
        "persian_markers": {str(p): sorted([w for w, q in FA_MARKERS.items() if q == p])
                            for p in (1, 2, 3)},
    }

    out = {
        "status": "ok",
        "note": ("Rule and controls are frozen in boundaries.md. The confirmatory "
                 "test is the Arabic held-split sign test. Everything else is "
                 "descriptive. units.tsv holds coordinates only, no words."),
        "settings": settings,
        "self_check": "passed",
        "census": {
            "records_seen": census["records_seen"],
            "records_malformed": census["records_malformed"],
            "litanies": census["litanies"],
            "units": census["units"],
            "labeled_words": census["labeled_words"],
            "by_panel_lang": bpl,
        },
        "families_total": len(fam),
        "report": report,
        "runtime_cpu_s": round(time.process_time() - t0, 3),
        "peak_rss_raw": peak_kb,
        "peak_rss_note": "Linux: kB; macOS: bytes.",
    }

    with open(os.path.join(out_dir, "boundaries.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)

    sys.stderr.write("stream.py: %d records, %d litanies, %d families; cpu %.1fs\n"
                     % (census["records_seen"], census["litanies"],
                        len(fam), time.process_time() - t0))


if __name__ == "__main__":
    main()
