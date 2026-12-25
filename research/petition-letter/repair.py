#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Why study.py missed the six-petition control. Diagnostics only.

    python3 -B repair.py RAW OUT

RAW  holds records.csv, forms.tsv, forms-index.tsv and records.tsv.
OUT  must be new or empty.

The script replays the frozen cue detector, then changes one thing at a time and
counts again. It compares BB00038 paragraph 27 with the values recorded in six.json.
It makes no cards and scores no strings. From other records it reports counts, places
where the six names recur, and single words that spell the cue or a close variant. The
result recorded in summary.json stays a failure whatever is found here. See note.md.

Look-alike letters in the rules are built from code points and named, so that they can
be told apart. The words quoted from six.json use Arabic kaf and yeh, as that file does.

Python 3.9 standard library, offline. Reads only RAW, writes only OUT.
"""

import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict, namedtuple
from itertools import groupby, zip_longest
from pathlib import Path

INPUTS = ("records.csv", "forms.tsv", "forms-index.tsv", "records.tsv")

KAF, PERSIAN_KAF, SWASH_KAF = map(chr, (0x0643, 0x06A9, 0x06AA))
YEH, PERSIAN_YEH, MAQSURA = map(chr, (0x064A, 0x06CC, 0x0649))
ALIF, ALIF_MADDA, ALIF_HAMZA, ALIF_BELOW, WASLA = map(
    chr, (0x0627, 0x0622, 0x0623, 0x0625, 0x0671))
HAMZA, WAW_HAMZA, YEH_HAMZA = map(chr, (0x0621, 0x0624, 0x0626))
SIN, LAM, WAW, HEH = map(chr, (0x0633, 0x0644, 0x0648, 0x0647))
TEH_MARBUTA, HEH_HAMZA, TATWEEL = map(chr, (0x0629, 0x06C0, 0x0640))
# Combining madda, hamza above, hamza below and small alif.
SEAT_MARKS = "".join(map(chr, (0x0653, 0x0654, 0x0655, 0x0670)))

# ------------------------------------------------------------------ recorded values

# From summary.json, the frozen run.
RECORDED_RUN = {
    "main_records": 22942,
    "cue_occurrences_in_main_records": 21,
    "runs_with_min_cues": 0,
    "six_names_reproduced": False,
}

# From six.json: the normalized word after each cue, with the number of consecutive uses.
TARGET_PIN, TARGET_PARA = "BB00038", 27
SOURCE = (
    ("بفردانيتك", 1), ("بربانيتك", 1), ("بديموميتك", 2), ("بحماديتك", 2),
    ("بياقوتيتك", 2), ("بقدوسيتك", 2), ("بيمينك", 2), ("بوصافيتك", 2),
    ("بمجاديتك", 2), ("بحقك", 2), ("بكافوريتك", 2), ("بملاكيتك", 1),
    ("بعظاميتك", 1), ("بديانيتك", 2), ("بلاهوتيتك", 2), ("بقيوميتك", 2),
    ("بديهوريتك", 2), ("بوحدانيتك", 2), ("بسبوحيتك", 2),
)
SOURCE_WORDS = [word for word, times in SOURCE for _ in range(times)]
RECORDED_PI = {
    "selected": SOURCE_WORDS,
    "letters": "فرددححييققييووممححككمعددللققددووسس",
    "odd": "فدحيقيومحكمدلقدوس",
    "even": "ردحيقيومحكعدلقدوس",
    "collapsed": "فردحيقيومحكمعدلقدوس",
}
RECORDED_HEADINGS = [[4, "فرد"], [16, "حي"], [25, "قيوم"],
                     [32, "حكم"], [49, "عدل"], [75, "قدوس"]]

# ------------------------------------------------------------------ copied from study.py

MIN_RUN = 6
DISCOVERY_SPLITS = frozenset("0123")
CUE = ALIF + SIN + ALIF + LAM + KAF
SIX_NAMES = ("فرد", "حي", "قيوم", "حكم", "عدل", "قدوس")
_TRANS = {
    ALIF_HAMZA: ALIF, ALIF_BELOW: ALIF, ALIF_MADDA: ALIF, WASLA: ALIF,
    MAQSURA: YEH, YEH_HAMZA: YEH,
    WAW_HAMZA: WAW,
    TEH_MARBUTA: HEH, HEH_HAMZA: HEH,
}


def normalize_ar(s):
    """The frozen normalizer, unchanged."""
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = "".join(_TRANS.get(ch, ch) for ch in s)
    return s.replace(TATWEEL, "")


def second_letter(token):
    """Second base letter with its marks, or None. Same result as in study.py."""
    out = []
    for ch in token:
        if unicodedata.combining(ch) and out:
            out[-1] += ch
        else:
            out.append(ch)
    return out[1] if len(out) >= 2 else None


# ------------------------------------------------------------------ copied from marks.py

LOOKALIKES = {
    0x06A9: KAF, 0x06AA: KAF, 0x06CC: YEH, 0x0671: ALIF, 0x0674: HAMZA,
    0x0629: HEH, 0x06BE: HEH, 0x06C0: HEH, 0x06C1: HEH, 0x06C2: HEH, 0x06D5: HEH,
}
SEATS = {
    0x0622: ALIF, 0x0623: ALIF, 0x0625: ALIF,
    0x0624: WAW, 0x0626: YEH, 0x0649: YEH,
}
NOT_LETTERS = TATWEEL + chr(0x06E5) + chr(0x06E6)
ASK = re.compile("[" + WAW + "ف]?" + LAM + "?[" + ALIF + "ن]" + SIN
                 + "[" + ALIF + YEH + HAMZA + "]{1,2}" + LAM + KAF)


def marks_fold(token):
    """marks.py fold(), second value: no marks and no hamza seats."""
    text = unicodedata.normalize("NFKC", token.translate(LOOKALIKES)).translate(LOOKALIKES)
    letters = []
    for ch in text:
        if ch == chr(0x0654):
            letters.append(HAMZA)
        elif ch.isalnum() and ch not in NOT_LETTERS:
            letters.append(ch)
    return "".join(letters).translate(SEATS)


# ------------------------------------------------------------------ the changes

KAFS = KAF + PERSIAN_KAF + SWASH_KAF
KAF_FOLD = {0x06A9: 0x0643, 0x06AA: 0x0643}
KAF_YEH_FOLD = {0x06A9: 0x0643, 0x06AA: 0x0643, 0x06CC: 0x064A}


def with_kaf(s):
    return normalize_ar(s).translate(KAF_FOLD)


def with_kaf_yeh(s):
    return normalize_ar(s).translate(KAF_YEH_FOLD)


ALIFS = ALIF + ALIF_HAMZA + ALIF_BELOW + ALIF_MADDA + WASLA
# asaluka with its hamza on a yeh, or standing alone. The protocol's cue excludes both.
OTHER_SEAT = re.compile("[" + ALIFS + "]" + SIN + "[" + YEH_HAMZA + HAMZA + "]" + LAM + KAF)
# Everything between sin and lam that the variant table lists, including nothing at all.
VARIANT = re.compile("[" + ALIFS + "]" + SIN + "[" + ALIFS + HAMZA + WAW_HAMZA + YEH_HAMZA
                     + MAQSURA + YEH + SEAT_MARKS + "]{0,3}" + LAM + KAF)


def seat_form(token):
    """One kaf and one yeh, no vowels or shadda, but alif and hamza seats kept."""
    text = unicodedata.normalize("NFC", token.translate(KAF_YEH_FOLD))
    return "".join(ch for ch in text if ch in SEAT_MARKS
                   or (unicodedata.category(ch) != "Mn" and ch != TATWEEL))


FROZEN, PREFILTER, NORMALIZER, DETECTOR, DETECTOR_YEH, WIDER = 1, 2, 4, 8, 16, 32
LISTED, MARKS_CUE, MARKS_ASK = 64, 128, 256


def detect(token):
    """Which versions of the detector accept this written token, as bits."""
    flags = 0
    stem = SIN in token and LAM in token
    if stem and any(kaf in token for kaf in KAFS):
        frozen_filter = KAF in token
        plain = normalize_ar(token)
        if plain == CUE:
            flags |= PREFILTER
            if frozen_filter:
                flags |= FROZEN
        if plain.translate(KAF_FOLD) == CUE:
            flags |= DETECTOR
            if frozen_filter:
                flags |= NORMALIZER
        if plain.translate(KAF_YEH_FOLD) == CUE:
            flags |= DETECTOR_YEH | WIDER | LISTED
        seated = seat_form(token)
        if OTHER_SEAT.fullmatch(seated):
            flags |= WIDER
        if VARIANT.fullmatch(seated):
            flags |= LISTED
    bare = marks_fold(token)
    if bare == CUE:
        flags |= MARKS_CUE
    if ASK.fullmatch(bare):
        flags |= MARKS_ASK
    return flags


Stage = namedtuple("Stage", "key status change bit letters")
STAGES = (
    Stage("0", "frozen", "study.py unchanged", FROZEN, normalize_ar),
    Stage("1", "encoding", "pre-filter also admits Persian kaf", PREFILTER, normalize_ar),
    Stage("1x", "side check", "normalizer folds Persian kaf, pre-filter frozen",
          NORMALIZER, normalize_ar),
    Stage("2", "encoding", "1, and normalizer folds Persian kaf in the cue only",
          DETECTOR, normalize_ar),
    Stage("3", "encoding", "2, and Persian kaf folded in the carried letters",
          DETECTOR, with_kaf),
    Stage("4", "encoding", "3, and Persian yeh folded in cue and carried letters",
          DETECTOR_YEH, with_kaf_yeh),
    Stage("5", "not adopted", "4, and other hamza seats accepted in the cue",
          WIDER, with_kaf_yeh),
)
EXPECTED = normalize_ar("".join(SIX_NAMES))


def read_cues(tokens, cues):
    """(cue index, following token, carried letter) for each cue with a usable next word."""
    out = []
    for i in cues:
        if i + 1 < len(tokens):
            letter = second_letter(tokens[i + 1])
            if letter is not None:
                out.append((i, tokens[i + 1], letter))
    return out


def reduced_string(letters, normalizer):
    """Consecutive letters with the same normalized base count once, as in study.py."""
    return "".join(base for base, _ in groupby(map(normalizer, letters)))


def mismatches(found, expected):
    """Positions that differ, counted from 1, or None when the lengths differ."""
    if len(found) != len(expected):
        return None
    return [n for n, (a, b) in enumerate(zip(found, expected), 1) if a != b]


def codepoints(text):
    return " ".join("U+%04X" % ord(ch) for ch in text)


# ------------------------------------------------------------------ self-test

WRITTEN_CUE = ALIF + SIN + ALIF_HAMZA + LAM + PERSIAN_KAF      # as in example.tsv
TOKEN_EXAMPLES = (
    ("Arabic kaf, hamza on alif",
     ALIF + SIN + ALIF_HAMZA + LAM + KAF, ["0", "1", "1x", "2", "3", "4", "5"]),
    ("Persian kaf, hamza on alif, as in example.tsv", WRITTEN_CUE, ["2", "3", "4", "5"]),
    ("Persian kaf, hamza on yeh, as in a constructed sentence in marks.py",
     ALIF + SIN + YEH_HAMZA + LAM + PERSIAN_KAF, ["5"]),
    ("no second alif", ALIF + SIN + LAM + PERSIAN_KAF, []),
    ("joined conjunction", WAW + WRITTEN_CUE, []),
)
# The recorded words respelled with Persian letters: where each stage should still differ.
STAGE_EXAMPLES = {"0": None, "1": None, "1x": None, "2": [5, 7, 11], "3": [5, 7],
                  "4": [], "5": []}


def self_test():
    problems = []
    for name, token, expected in TOKEN_EXAMPLES:
        found = [stage.key for stage in STAGES if detect(token) & stage.bit]
        if found != expected:
            problems.append({"example": name, "expected": expected, "found": found})
    tokens = []
    for word in SOURCE_WORDS:
        tokens.append(WRITTEN_CUE)
        tokens.append(word.replace(KAF, PERSIAN_KAF).replace(YEH, PERSIAN_YEH))
    for stage in STAGES:
        found = target_at_stage(tokens, stage)["mismatches"]
        if found != STAGE_EXAMPLES[stage.key]:
            problems.append({"example": "respelled petitions, stage " + stage.key,
                             "expected": STAGE_EXAMPLES[stage.key], "found": found})
    return problems


# ------------------------------------------------------------------ the known paragraph

def target_at_stage(tokens, stage):
    cues = [i for i, token in enumerate(tokens) if detect(token) & stage.bit]
    letters = [letter for _, _, letter in read_cues(tokens, cues)]
    reduced = reduced_string(letters, stage.letters)
    return {"cues": len(cues), "carried": len(letters), "reduced": reduced,
            "reduced_length": len(reduced), "mismatches": mismatches(reduced, EXPECTED),
            "equal": reduced == EXPECTED}


def replay_source(target):
    """The digital half of six.py, read from forms.tsv at stage 4."""
    headings = []
    for para in sorted(target):
        w = [word for word in map(with_kaf_yeh, target[para]) if word]
        if len(w) >= 3 and w[0] == "يا" and w[2] == "الدعاء":
            headings.append([para, w[1]])
    result = {"headings": headings, "headings_equal": headings == RECORDED_HEADINGS}
    tokens = target.get(TARGET_PARA)
    if tokens is None:
        result["paragraph_found"] = False
        return result, []
    cues = [i for i, token in enumerate(tokens) if detect(token) & DETECTOR_YEH]
    read = read_cues(tokens, cues)
    selected = [with_kaf_yeh(word) for _, word, _ in read]
    letters = "".join(with_kaf_yeh(letter) for _, _, letter in read)
    found = {
        "selected": selected, "letters": letters, "odd": letters[::2], "even": letters[1::2],
        "collapsed": reduced_string([letter for _, _, letter in read], with_kaf_yeh),
    }
    result.update({
        "paragraph_found": True,
        "tokens": len(tokens),
        "found": found,
        "blocks": [[key, len(list(group))] for key, group in groupby(letters)],
        "equal_to_six_json": {name: found[name] == RECORDED_PI[name] for name in RECORDED_PI},
        "every_selected_word_begins_with_ba": all(w.startswith("ب") for w in selected),
    })
    rows = []
    for n, (hit, recorded) in enumerate(zip_longest(read, SOURCE_WORDS), 1):
        if hit is None:
            rows.append([n, "", "", "", "", "", "", recorded, 0])
            continue
        i, word, letter = hit
        plain = with_kaf_yeh(word)
        rows.append([n, i + 1, tokens[i], codepoints(tokens[i]), word, plain,
                     with_kaf_yeh(letter), recorded or "", int(plain == recorded)])
    return result, rows


# ------------------------------------------------------------------ reading RAW

LETTERS = (
    ("U+0643 Arabic kaf", KAF), ("U+06A9 Persian kaf", PERSIAN_KAF),
    ("U+06AA swash kaf", SWASH_KAF), ("U+064A Arabic yeh", YEH),
    ("U+06CC Persian yeh", PERSIAN_YEH), ("U+0649 alif maqsura", MAQSURA),
    ("U+0626 yeh with hamza", YEH_HAMZA),
)


def load_mains(raw):
    """Main records only, as in study.py."""
    mains = {}
    with (raw / "records.csv").open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            pin = (row.get("pin") or "").strip()
            if pin and pin == (row.get("family") or "").strip():
                mains[pin] = {name: (row.get(name) or "").strip()
                              for name in ("panel", "lang", "split")}
    return mains


def new_tally():
    return {"cues": 0, "carried": 0, "by_record": Counter(), "runs": 0,
            "paragraphs_with_min_cues": 0, "open_runs": 0, "open_records": set(),
            "six_name_runs": []}


def add_paragraph(tally, stage, pin, para, split, tokens, hits):
    cues = [i for i, flags in hits if flags & stage.bit]
    if not cues:
        return
    letters = [letter for _, _, letter in read_cues(tokens, cues)]
    tally["cues"] += len(cues)
    tally["carried"] += len(letters)
    tally["by_record"][pin] += len(cues)
    tally["paragraphs_with_min_cues"] += len(cues) >= MIN_RUN
    if len(letters) < MIN_RUN:
        return
    tally["runs"] += 1
    if split in DISCOVERY_SPLITS:
        tally["open_runs"] += 1
        tally["open_records"].add(pin)
    if reduced_string(letters, stage.letters) == EXPECTED:
        tally["six_name_runs"].append({"pin": pin, "paragraph": para, "split": split})


def scan_forms(raw, mains):
    memo = {}
    data = {
        "tallies": {stage.key: new_tally() for stage in STAGES},
        "target": {}, "bad_rows": 0, "tokens_main": 0, "asks": 0,
        "letters": defaultdict(Counter), "kafs": defaultdict(set),
        "variants": {}, "marks_only": Counter(), "repair_only": Counter(),
    }
    with (raw / "forms.tsv").open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            pin, tokens = parts[0].strip(), parts[2:]
            try:
                para = int(parts[1])
            except ValueError:
                data["bad_rows"] += 1
                continue
            if pin == TARGET_PIN:
                data["target"][para] = tokens
            main = mains.get(pin)
            if main is not None:
                data["tokens_main"] += len(tokens)
                counts = data["letters"][main["panel"]]
                for name, ch in LETTERS:
                    counts[name] += line.count(ch)
                kafs = data["kafs"][pin]
                if KAF in line:
                    kafs.add("Arabic")
                if PERSIAN_KAF in line or SWASH_KAF in line:
                    kafs.add("Persian")
            hits = []
            for i, token in enumerate(tokens):
                flags = memo.get(token)
                if flags is None:
                    flags = memo[token] = detect(token)
                if flags:
                    hits.append((i, flags))
            if not hits:
                continue
            for i, flags in hits:
                if flags & LISTED:
                    add_variant(data["variants"], tokens[i], flags, pin, para, main is not None)
                if main is not None:
                    data["asks"] += bool(flags & MARKS_ASK)
                    if flags & MARKS_CUE and not flags & DETECTOR_YEH:
                        data["marks_only"][tokens[i]] += 1
                    if flags & DETECTOR_YEH and not flags & MARKS_CUE:
                        data["repair_only"][tokens[i]] += 1
            if main is not None:
                for stage in STAGES:
                    add_paragraph(data["tallies"][stage.key], stage, pin, para,
                                  main["split"], tokens, hits)
    return data


def add_variant(variants, token, flags, pin, para, is_main):
    if flags & DETECTOR_YEH:
        status = "cue under the frozen alif folding"
    elif flags & WIDER:
        status = "other hamza seat, not adopted"
    else:
        status = "listed only, may be another word"
    kaf = "+".join(sorted({"U+%04X" % ord(ch) for ch in token if ch in KAFS}))
    row = variants.setdefault((status, seat_form(token), kaf),
                              {"main": 0, "all": 0, "records": set(), "target": 0})
    row["all"] += 1
    row["target"] += pin == TARGET_PIN and para == TARGET_PARA
    if is_main:
        row["main"] += 1
        row["records"].add(pin)


def load_index(raw):
    words = {}
    with (raw / "forms-index.tsv").open(encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 3:
                words[parts[0]] = parts[2]
    return words


def scan_ids(raw, mains, words):
    """Cue counts from the collection's own normalized words, a check from a separate file."""
    cue_ids = {key for key, word in words.items() if with_kaf_yeh(word) == CUE}
    ask_ids = {key for key, word in words.items() if ASK.fullmatch(marks_fold(word))}
    watch = cue_ids | ask_ids
    by_record, uses, target, bad = {}, Counter(), None, 0
    with (raw / "records.tsv").open(encoding="utf-8") as fh:
        for line in fh:
            parts = line.split()
            if not parts:
                continue
            try:
                count = int(parts[4])
                ends = [int(x) for x in parts[5:5 + count]]
                total = int(parts[5 + count])
            except (IndexError, ValueError):
                bad += 1
                continue
            ids = parts[6 + count:]
            if len(ids) != total or (ends[-1] if ends else 0) != total:
                bad += 1
                continue
            pin = parts[0]
            if pin == TARGET_PIN and count >= TARGET_PARA:
                span = ids[ends[TARGET_PARA - 2]:ends[TARGET_PARA - 1]]
                target = [words.get(key, "") for key in span]
            if pin in mains:
                found = Counter(key for key in ids if key in watch)
                uses.update(found)
                by_record[pin] = sum(found[key] for key in cue_ids)
    return {"cue_ids": cue_ids, "ask_ids": ask_ids, "by_record": by_record, "uses": uses,
            "target": target, "bad_rows": bad}


def compare_target(index_words, tokens):
    """Paragraph 27 in the collection's normalized words, with six.py's literal cue test."""
    if not index_words or not tokens:
        return {"available": False}
    selected = [index_words[i + 1] for i, word in enumerate(index_words[:-1]) if word == CUE]
    mine = [with_kaf_yeh(token) for token in tokens]
    same_length = len(mine) == len(index_words)
    differ = [[n, a, b] for n, (a, b) in enumerate(zip(mine, index_words), 1) if a != b]
    return {
        "available": True,
        "same_number_of_words": same_length,
        "words_that_differ_from_stage_4": len(differ) if same_length else None,
        "first_differences": differ[:20] if same_length else [],
        "six_py_cue_test_selects": len(selected),
        "selection_equal_to_six_json": selected == SOURCE_WORDS,
    }


# ------------------------------------------------------------------ report

def spellings(counter):
    return [{"written": token, "codepoints": codepoints(token), "count": n}
            for token, n in counter.most_common(20)]


def save_tsv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def save_json(path, value):
    with path.open("w", encoding="utf-8") as fh:
        json.dump(value, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def stage_rows(tallies, tokens):
    rows = []
    for stage in STAGES:
        t = tallies[stage.key]
        rows.append({
            "stage": stage.key, "status": stage.status, "change": stage.change,
            "cues_main": t["cues"], "carried_letters_main": t["carried"],
            "records_with_cue": len(t["by_record"]),
            "paragraphs_with_min_cues": t["paragraphs_with_min_cues"],
            "runs": t["runs"], "runs_splits_0_3": t["open_runs"],
            "records_with_runs_splits_0_3": len(t["open_records"]),
            "six_name_runs": t["six_name_runs"],
            "target_paragraph": None if tokens is None else target_at_stage(tokens, stage),
        })
    return rows


def main(argv):
    if len(argv) != 3:
        sys.stderr.write("usage: python3 -B repair.py RAW OUT\n")
        return 2
    raw, out = Path(argv[1]), Path(argv[2])
    missing = [name for name in INPUTS if not (raw / name).is_file()]
    if missing:
        sys.stderr.write("missing in RAW: %s\n" % ", ".join(missing))
        return 2
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        sys.stderr.write("OUT must be new or empty: %s\n" % out)
        return 2
    out.mkdir(parents=True, exist_ok=True)

    problems = self_test()
    if problems:
        save_json(out / "diagnostics.json",
                  {"stopped": "constructed examples misread, RAW not read", "examples": problems})
        sys.stderr.write("self-test failed: see diagnostics.json\n")
        return 1

    mains = load_mains(raw)
    data = scan_forms(raw, mains)
    words = load_index(raw)
    ids = scan_ids(raw, mains, words)
    tallies, target = data["tallies"], data["target"]
    tokens = target.get(TARGET_PARA)
    stages = stage_rows(tallies, tokens)
    source, petitions = replay_source(target)

    replayed = {
        "main_records": len(mains),
        "cue_occurrences_in_main_records": tallies["0"]["cues"],
        "runs_with_min_cues": tallies["0"]["runs"],
        "six_names_reproduced": bool(tallies["0"]["six_name_runs"]),
    }
    repaired = tallies["4"]["by_record"]
    differ = sorted(pin for pin, n in ids["by_record"].items() if n != repaired[pin])
    arabic_kaf_cues = sum(row["main"] for (status, _, kaf), row in data["variants"].items()
                          if status.startswith("cue") and kaf == "U+0643")
    kaf_classes = Counter(" and ".join(sorted(kinds)) or "no kaf"
                          for kinds in data["kafs"].values())

    checks = {
        "stage 0 equals the recorded frozen run": replayed == RECORDED_RUN,
        "pre-filter change alone leaves the count unchanged":
            tallies["1"]["cues"] == tallies["0"]["cues"],
        "normalizer change alone leaves the count unchanged":
            tallies["1x"]["cues"] == tallies["0"]["cues"],
        "Persian yeh leaves the cue count unchanged":
            tallies["4"]["cues"] == tallies["3"]["cues"],
        "every frozen cue is written with Arabic kaf":
            arabic_kaf_cues == tallies["0"]["cues"],
        "digital half of six.json reproduced at stage 4":
            all(source.get("equal_to_six_json", {"paragraph": False}).values()),
        "headings of six.json reproduced": source["headings_equal"],
        "stage 4 and records.tsv give the same cue count in every shared main record":
            bool(ids["by_record"]) and not differ,
    }

    save_json(out / "diagnostics.json", {
        "purpose": "diagnosis of a failed control; no cards, no reading test, no discovery",
        "kept_failure": {
            "recorded_in_summary_json": RECORDED_RUN,
            "replayed_at_stage_0": replayed,
            "standing": "The frozen run failed to reproduce the six names. Later stages were "
                        "written after that failure and do not replace it.",
        },
        "checks": checks,
        "target_record": {"pin": TARGET_PIN, "paragraph": TARGET_PARA,
                          "main_record": mains.get(TARGET_PIN)},
        "stages": stages,
        "source_benchmark": source,
        "not_reproducible_from_RAW":
            "The Princeton readings in six.py are a hand transcription of an image.",
        "marks_py_comparison": {
            "asking_verbs_main": data["asks"],
            "asking_verbs_target_paragraph":
                None if tokens is None else sum(bool(detect(t) & MARKS_ASK) for t in tokens),
            "asaluka_in_marks_py_but_not_stage_4": sum(data["marks_only"].values()),
            "asaluka_in_marks_py_but_not_stage_4_spellings": spellings(data["marks_only"]),
            "asaluka_at_stage_4_but_not_marks_py": sum(data["repair_only"].values()),
            "asaluka_at_stage_4_but_not_marks_py_spellings": spellings(data["repair_only"]),
        },
        "collection_index_comparison": {
            "index_words_equal_to_cue":
                [{"word": words[key], "codepoints": codepoints(words[key]),
                  "uses_main": ids["uses"][key]} for key in sorted(ids["cue_ids"])],
            "index_words_marks_py_calls_asking":
                [{"word": words[key], "codepoints": codepoints(words[key]),
                  "uses_main": ids["uses"][key]} for key in sorted(ids["ask_ids"])],
            "main_records_compared": len(ids["by_record"]),
            "cues_in_records_tsv": sum(ids["by_record"].values()),
            "cues_at_stage_4": tallies["4"]["cues"],
            "records_that_differ": len(differ),
            "first_records_that_differ":
                [{"pin": pin, "records_tsv": ids["by_record"][pin], "stage_4": repaired[pin]}
                 for pin in differ[:20]],
            "target_paragraph": compare_target(ids["target"], tokens),
        },
        "letter_encoding": {
            "forms_main_records_by_panel":
                {panel: dict(counts) for panel, counts in sorted(data["letters"].items())},
            "main_records_by_kaf_used": dict(kaf_classes),
            "index_words_containing":
                {name: sum(ch in word for word in words.values()) for name, ch in LETTERS},
        },
        "input": {"tokens_main": data["tokens_main"],
                  "forms_rows_with_bad_paragraph_number": data["bad_rows"],
                  "records_tsv_rows_not_parsed": ids["bad_rows"]},
    })

    save_tsv(out / "stages.tsv",
             ["stage", "status", "change", "cues_main", "carried_letters_main",
              "records_with_cue", "paragraphs_with_min_cues", "runs", "runs_splits_0_3",
              "records_with_runs_splits_0_3", "six_name_runs", "target_cues",
              "target_reduced_length", "target_mismatches", "target_equal"],
             [[r["stage"], r["status"], r["change"], r["cues_main"], r["carried_letters_main"],
               r["records_with_cue"], r["paragraphs_with_min_cues"], r["runs"],
               r["runs_splits_0_3"], r["records_with_runs_splits_0_3"], len(r["six_name_runs"])]
              + target_cells(r["target_paragraph"]) for r in stages])
    save_tsv(out / "variants.tsv",
             ["status", "form", "codepoints", "kaf_written", "main_occurrences",
              "main_records", "all_occurrences", "in_target_paragraph"],
             [[status, form, codepoints(form), kaf, row["main"], len(row["records"]),
               row["all"], row["target"]]
              for (status, form, kaf), row in sorted(data["variants"].items())])
    save_tsv(out / "petitions.tsv",
             ["n", "cue_word_from_1", "written_cue", "cue_codepoints", "written_word",
              "normalized_word", "letter", "six_json_word", "equal"], petitions)

    for name, passed in checks.items():
        print("%s: %s" % ("yes" if passed else "NO", name))
    return 0


def target_cells(found):
    if found is None:
        return ["", "", "paragraph missing", ""]
    places = found["mismatches"]
    if places is None:
        text = "length differs"
    else:
        text = ",".join(map(str, places)) or "none"
    return [found["cues"], found["reduced_length"], text, int(found["equal"])]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
