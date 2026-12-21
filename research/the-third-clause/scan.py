"""Index the two ¶9 formulae and the declared seven-noun controls in pinned PI."""

import argparse
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "all-records"))
from inclusion import inv, readings, write  # noqa: E402

ARABIC_MARKS = "".join(
    chr(code)
    for code in range(0x600, 0x900)
    if unicodedata.category(chr(code)).startswith("M")
)
WORD = re.compile(r"[^\W\d_](?:[^\W\d_]|[" + ARABIC_MARKS + r"])*|\d+")
FOLD = str.maketrans("أإآٱىیےکڪ", "اااايييكك", ARABIC_MARKS + "ـ")
OPEN = ("جعل", "الله", "لي", "من")
REFRAIN = ("قل", "ان", "يا", "كل")
THING = {"شيء", "شيئ", "شئ", "شي", "شييء"}
NOUNS = (
    ("مشية", "مشيئة", "مشيت"),
    ("ارادة", "ارادت"),
    ("قدر", "قدرة", "قدرت", "قدره"),
    ("قضاء",),
    ("اذن",),
    ("اجل",),
    ("كتاب",),
)
OBJECTS = (
    ("مشيته", "مشيئته"),
    ("ارادته",),
    ("قدره", "قدرته"),
    ("قضائه", "قضاءه", "قضاؤه"),
    ("اذنه",),
    ("اجله",),
    ("كتابه",),
)
CONTROL_WINDOW = 7 * 16
FAMILY = "BB00003"
TABLES = {
    "hits.csv": (
        "pin",
        "main",
        "paragraph",
        "start",
        "end",
        "formula",
        "original_link",
    ),
    "clauses.csv": (
        "pin",
        "main",
        "paragraph",
        "start",
        "end",
        "refrain_start",
        "word_count",
        "run_start",
        "run_slot",
        "kind",
        "role",
        "written_noun",
        "written_middle",
        "original_link",
    ),
    "runs.csv": (
        "pin",
        "main",
        "paragraph",
        "start",
        "end",
        "clauses",
        "regular",
        "short",
        "other",
        "kinds",
        "word_counts",
        "noun_slots",
        "original_link",
    ),
    "controls.csv": (
        "pin",
        "main",
        "paragraph",
        "start",
        "end",
        "construction",
        "noun_slots",
        "positions",
        "original_link",
    ),
    "repeated.csv": (
        "pin",
        "main",
        "openings",
        "refrains",
        "first_opening_paragraph",
        "first_refrain_paragraph",
    ),
}


@lru_cache(maxsize=100_000)
def normalize(word):
    return unicodedata.normalize("NFKC", word).translate(FOLD)


def tokens(text):
    written = WORD.findall(text)
    return written, tuple(map(normalize, written))


def formulae(words):
    for i, word in enumerate(words):
        if word in ("ما", "وما") and words[i + 1 : i + 5] == OPEN:
            start = i - 1 if word == "ما" and i and words[i - 1] == "و" else i
            yield "opening", start, i + 5
        if (
            word == "قل"
            and i + 5 < len(words)
            and words[i : i + 4] == REFRAIN
            and words[i + 4] in THING
            and words[i + 5] == "تشكرون"
        ):
            yield "refrain", i, i + 6


def classify(middle):
    if middle == ("قدر", "الا", "ذات", "قدره"):
        return "primary"
    if middle == ("قدرة", "الا", "ذات", "قدرته"):
        return "auxiliary_full"
    if middle in (("قدرة",), ("قدره",), ("قدر",)):
        return {"قدرة": "short_ta", "قدره": "short_ha", "قدر": "short_base"}[middle[0]]
    if len(middle) == 1:
        return "short"
    if len(middle) == 4 and middle[1:3] == ("الا", "ذات"):
        noun, possessive = middle[0], middle[-1]
        for variants, objects in zip(NOUNS, OBJECTS):
            if noun in variants and possessive in objects:
                return "regular"
        if possessive == noun + "ه" or (
            noun.endswith("ة") and possessive == noun[:-1] + "ته"
        ):
            return "regular"
    return "other"


def noun_map(groups):
    return {form: i for i, variants in enumerate(groups, 1) for form in variants}


NOUN_SLOT = noun_map(NOUNS)
OBJECT_SLOT = noun_map(OBJECTS)
LIST_SLOT = {
    prefix + form: slot
    for form, slot in NOUN_SLOT.items()
    for prefix in ("", "ال", "و", "وال")
}


CLUSTER_SLOT = LIST_SLOT | {
    prefix + form: slot
    for form, slot in (NOUN_SLOT | OBJECT_SLOT).items()
    for prefix in ("", "و", "ب", "بال", "وب", "وبال")
}


def packets(anchors):
    """Yield inclusion-minimal spans containing each of the seven slots."""
    counts = Counter()
    left = 0
    for right, (_, slot) in enumerate(anchors):
        counts[slot] += 1
        while counts[anchors[left][1]] > 1:
            counts[anchors[left][1]] -= 1
            left += 1
        if len(counts) == len(NOUNS):
            yield anchors[left : right + 1]
            del counts[anchors[left][1]]
            left += 1


def controls(words):
    mentions = []
    exceptions = []
    listed = []
    clustered = []
    for i, word in enumerate(words):
        if word in ("من", "ومن") and i + 1 < len(words):
            slot = NOUN_SLOT.get(words[i + 1].removeprefix("ال"))
            if slot:
                mentions.append((i + 1, slot))
        if word == "ذات" and i and words[i - 1] == "الا" and i + 1 < len(words):
            slot = OBJECT_SLOT.get(words[i + 1])
            if slot:
                exceptions.append((i + 1, slot))
        if word in LIST_SLOT:
            listed.append((i, LIST_SLOT[word]))
        if word in CLUSTER_SLOT:
            clustered.append((i, CLUSTER_SLOT[word]))
    for kind, anchors in (
        ("min_noun", mentions),
        ("illa_dhat_possessive", exceptions),
        ("bare_list", listed),
        ("seven_noun_cluster", clustered),
    ):
        for packet in packets(anchors):
            positions, slots = zip(*packet)
            if kind == "bare_list":
                gaps = zip(positions, positions[1:])
                if any(words[a + 1 : b] not in ((), ("و",)) for a, b in gaps):
                    continue
            if positions[-1] - positions[0] < CONTROL_WINDOW:
                yield {
                    "construction": kind,
                    "start": positions[0] + 1,
                    "end": positions[-1] + 1,
                    "noun_slots": " ".join(map(str, slots)),
                    "positions": " ".join(str(i + 1) for i in positions),
                }


def clauses_and_runs(words, written, hits):
    groups = []
    active_open = None
    for kind, start, end in hits:
        if kind == "opening":
            active_open = start, end
            continue
        if active_open is None:
            continue
        opening_start, opening_end = active_open
        active_open = None
        middle = words[opening_end:start]
        if not groups or groups[-1][-1]["end"] != opening_start:
            groups.append([])
        current = groups[-1]
        current.append(
            {
                "start": opening_start + 1,
                "end": end,
                "refrain_start": start + 1,
                "word_count": end - opening_start,
                "run_start": current[0]["start"] if current else opening_start + 1,
                "run_slot": len(current) + 1,
                "kind": classify(middle),
                "role": NOUN_SLOT.get(middle[0], "") if middle else "",
                "written_noun": written[opening_end] if middle else "",
                "written_middle": " ".join(
                    written[opening_end : min(start, opening_end + 6)]
                ),
            }
        )
    return groups


def summarize_run(clauses):
    kinds = [clause["kind"] for clause in clauses]
    return {
        "start": clauses[0]["start"],
        "end": clauses[-1]["end"],
        "clauses": len(clauses),
        "regular": sum(
            kind in ("regular", "primary", "auxiliary_full") for kind in kinds
        ),
        "short": sum(kind.startswith("short") for kind in kinds),
        "other": kinds.count("other"),
        "kinds": " ".join(kinds),
        "word_counts": " ".join(str(clause["word_count"]) for clause in clauses),
        "noun_slots": " ".join(str(clause["role"] or "-") for clause in clauses),
    }


def compute(base, out):
    tables = {name: [] for name in TABLES}
    stats = {
        panel: Counter()
        for panel in ("BB", "BH", "book_of_names_family", "book_of_names")
    }
    for pin, family, paragraphs in readings(base):
        labels = [pin[:2]]
        if family == FAMILY:
            labels.append("book_of_names_family")
        if pin == FAMILY:
            labels.append("book_of_names")
        totals = Counter(records=1, paragraphs=len(paragraphs))
        first_para = {}
        for paragraph, source in paragraphs:
            written, words = tokens(source)
            location = dict(pin=pin, main=family, paragraph=paragraph)
            location["original_link"] = inv.link(pin, paragraph)
            hits = list(formulae(words))
            for kind, start, end in hits:
                tables["hits.csv"].append(
                    dict(location, formula=kind, start=start + 1, end=end)
                )
                totals[kind] += 1
                first_para.setdefault(kind, paragraph)
            for run in clauses_and_runs(words, written, hits):
                totals["paired_clauses"] += len(run)
                tables["clauses.csv"].extend(dict(location, **clause) for clause in run)
                totals["runs"] += 1
                totals["repeated_runs"] += len(run) > 1
                tables["runs.csv"].append(dict(location, **summarize_run(run)))
            for control in controls(words):
                tables["controls.csv"].append(dict(location, **control))
                totals[control["construction"]] += 1
        totals["opening_records"] = int(totals["opening"] > 0)
        totals["refrain_records"] = int(totals["refrain"] > 0)
        totals["both_formulae_records"] = int(
            totals["opening"] > 0 and totals["refrain"] > 0
        )
        totals["repeated_opening_records"] = int(totals["opening"] > 1)
        totals["repeated_refrain_records"] = int(totals["refrain"] > 1)
        if totals["opening"] > 1 or totals["refrain"] > 1:
            tables["repeated.csv"].append(
                dict(
                    pin=pin,
                    main=family,
                    openings=totals["opening"],
                    refrains=totals["refrain"],
                    first_opening_paragraph=first_para.get("opening", ""),
                    first_refrain_paragraph=first_para.get("refrain", ""),
                )
            )
        for label in labels:
            stats[label].update(totals)
    for name, rows in tables.items():
        rows.sort(
            key=lambda row: (row["pin"], row.get("paragraph", 0), row.get("start", 0))
        )
        write(out / name, rows, TABLES[name])
    for counts in stats.values():
        for key in (
            "opening",
            "refrain",
            "paired_clauses",
            "runs",
            "repeated_runs",
            "min_noun",
            "illa_dhat_possessive",
            "bare_list",
            "seven_noun_cluster",
        ):
            counts.setdefault(key, 0)
    (out / "scan.json").write_text(
        json.dumps(stats, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    compute(args.collection, args.out)
