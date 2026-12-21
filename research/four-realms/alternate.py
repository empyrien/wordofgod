"""Count two-mark noun predictions in the pinned primary originals."""

import collections
import csv
import json
from pathlib import Path
import sys
import unicodedata

RESEARCH = Path(__file__).resolve().parents[1]
COLLECTION = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(exist_ok=True, parents=True)
sys.dont_write_bytecode = True
sys.path.insert(0, str(RESEARCH / "partial-inventory"))
import inventory  # noqa: E402

M, J, L, R, N, G, B = "ملكوت جبروت لاهوت ياقوت ناسوت جلال جمال".split()
RULES = {M: [L, R, N, G, B], L: [M, N]}
LABEL = {M: "MJ", L: "LJ"}
LENGTH = {M: 3, L: 2}
REALMS = set([M, J, L, N])
SCAN = REALMS | {R}
PREFIXES = [
    c + p for c in ["", "و", "ف"] for p in ["", "ب", "ك", "ل", "ال", "بال", "كال", "لل"]
]
FORMS = {p + n: n for p in PREFIXES for n in SCAN | {G, B}}


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def raw_spellings(paragraph, expected):
    previous = 0
    spellings = []
    normalized = []
    in_word = False
    for i, char in enumerate(paragraph + " "):
        is_letter = char.isalpha() and "ARABIC" in unicodedata.name(char, "")
        is_mark = unicodedata.category(char).startswith("M") or char in "ـ\u200c\u200d"
        if is_letter:
            if not in_word:
                previous = i
            in_word = True
        elif not is_mark and in_word:
            original = paragraph[previous:i]
            words = inventory.normalize(original).split()
            normalized.extend(words)
            spellings.extend([original] * len(words))
            in_word = False
    return spellings if normalized == expected else None


def editaway(word, expected):
    if not word:
        return False
    for prefix in PREFIXES:
        if word.startswith(prefix):
            bare = word[len(prefix) :]
            if len(bare) + 1 == len(expected) and any(
                expected[:i] + expected[i + 1 :] == bare for i in range(len(expected))
            ):
                return True
            if len(bare) == len(expected) + 1 and any(
                bare[:i] + bare[i + 1 :] == expected for i in range(len(bare))
            ):
                return True
    return False


def splits_around(tokens, pos, expect):
    return [
        {"position": i + 1, "tokens": tokens[i : i + 2]}
        for i in (pos - 1, pos)
        if 0 <= i < len(tokens) - 1
        and FORMS.get(tokens[i + 1]) != expect
        and FORMS.get(tokens[i] + tokens[i + 1]) == expect
    ]


families = {
    r["pin"]: r["main"] for r in read_csv(RESEARCH / "text-families/components.csv")
}
discovery = families["BH00648"]
windows = collections.defaultdict(list)
window_checks = collections.defaultdict(list)
old_families = set()
for row in read_csv(RESEARCH / "four-realms/windows.csv"):
    if row["family"] == discovery:
        continue
    windows[(row["pin"], int(row["paragraph"]))].append(
        (int(row["start"]) - 1, int(row["end"]) - 1)
    )
    old_families.add(row["family"])
    window_checks[(row["pin"], int(row["paragraph"]))].append(
        (list(map(int, row["positions"].split())), row["order"].split())
    )

rows = []
coverage = collections.Counter()
checked_windows = 0
for pin, meta, raw in sorted(inventory.records(COLLECTION), key=lambda r: r[0]):
    family = families[pin]
    if family == discovery:
        continue
    coverage[pin[:2]] += 1
    for pn, paragraph in enumerate(inventory.paragraphs(raw), 1):
        tokens = inventory.normalize(paragraph).split()
        canon = [FORMS.get(t) for t in tokens]
        for positions, order in window_checks.get((pin, pn), []):
            assert [canon[pos - 1] for pos in positions] == order, (pin, pn, positions)
            checked_windows += 1
        marks = [(i, noun) for i, noun in enumerate(canon) if noun in REALMS]
        spellings = None
        attempted_alignment = False
        for (i, noun), (j, second) in zip(marks, marks[1:]):
            gap = j - i
            if noun not in RULES or second != J or not 1 <= gap <= 19:
                continue
            if not attempted_alignment:
                spellings = raw_spellings(paragraph, tokens)
                attempted_alignment = True
            expected = RULES[noun]
            length = LENGTH[noun]
            wp = windows[(pin, pn)]
            row = {
                "pin": pin,
                "author": pin[:2],
                "family": family,
                "family_representative": pin == family,
                "paragraph": pn,
                "type": LABEL[noun],
                "first": i + 1,
                "second": j + 1,
                "g": gap,
                "old_family": family in old_families,
                "old_window": any(a <= i and j <= b for a, b in wp),
                "overlap_window": any(i <= b and j >= a for a, b in wp),
                "starts_window": any(i == a for a, b in wp),
                "starts_at_window_mark": any(a <= i <= b for a, b in wp),
            }
            row["available"] = [
                j + k * gap < len(tokens) for k in range(1, len(expected) + 1)
            ]
            for offset, label in [(-1, "earlier"), (0, "exact"), (1, "later")]:
                at = [j + k * gap + offset for k in range(1, len(expected) + 1)]
                observed = [canon[p] if p < len(tokens) else None for p in at]
                row[label] = [got == want for got, want in zip(observed, expected)]
                row[label + "_normalized"] = [
                    tokens[p] if p < len(tokens) else None for p in at
                ]
                row[label + "_original"] = [
                    spellings[p] if spellings is not None and p < len(tokens) else None
                    for p in at
                ]
            row["original_alignment"] = spellings is not None
            next_named = [
                (p, c) for p, c in enumerate(canon[j + 1 :], j + 1) if c in SCAN
            ][:length]
            row["scan_nouns"] = [c for _, c in next_named]
            row["scan_positions"] = [p + 1 for p, _ in next_named]
            row["scan"] = [
                k < len(next_named) and next_named[k][1] == expected[k]
                for k in range(length)
            ]
            row["letter_count_variant"] = [
                editaway(w, e) and not hit
                for w, e, hit in zip(row["exact_normalized"], expected, row["exact"])
            ]
            row["split_at"] = [
                splits_around(tokens, j + (k + 1) * gap, e)
                if not row["exact"][k]
                else []
                for k, e in enumerate(expected)
            ]
            row["split_variant"] = [bool(splits) for splits in row["split_at"]]
            if noun == M:
                last = j + length * gap
                tail = [
                    (p, c)
                    for p, c in enumerate(canon[last + 1 :], last + 1)
                    if c in SCAN | {G, B}
                ][:2]
                row["following_named"] = [c for _, c in tail]
                row["following_named_positions"] = [p + 1 for p, _ in tail]
                row["following_written"] = tokens[last + 1 : last + 3]
                for label, ruby in [
                    ("exact", j + 2 * gap if row["exact"][1] else None),
                    ("scan", next_named[1][0] if row["scan"][1] else None),
                ]:
                    if ruby is not None:
                        common = ruby - 1
                        skip = common - 1 if tokens[common] == "و" else common
                        row[label + "_ruby_prior"] = tokens[common]
                        row[label + "_ruby_prior_skip_waw"] = (
                            tokens[skip] if skip >= 0 else None
                        )
            rows.append(row)


def only_first(selected):
    seen = set()
    for r in selected:
        key = (r["family"], r["type"])
        if key not in seen:
            seen.add(key)
            yield r


def count_group(group, rule):
    length = LENGTH[rule]
    n = len(RULES[rule])
    result = {"starts": len(group)}
    for pred in [
        "available",
        "exact",
        "earlier",
        "later",
        "scan",
        "letter_count_variant",
        "split_variant",
    ]:
        result[pred] = [
            sum(r[pred][i] for r in group)
            for i in range(length if pred == "scan" else n)
        ]
        if pred in ["exact", "earlier", "later", "scan", "available"]:
            result[pred + "_short_complete"] = sum(all(r[pred][:length]) for r in group)
    if rule == M:
        short = [r for r in group if all(r["exact"][:length])]
        for label, subset in [("all", group), ("short_exact", short)]:
            result["extension_" + label] = {
                "n": len(subset),
                "availability": [
                    sum(r["available"][i] for r in subset) for i in (3, 4)
                ],
                "exact": [sum(r["exact"][i] for r in subset) for i in (3, 4)],
                "exact_both": sum(all(r["exact"][3:]) for r in subset),
                "after_correct_first": {
                    "starts": sum(r["exact"][3] for r in subset),
                    "second_exact": sum(all(r["exact"][3:]) for r in subset),
                },
                "second_available_after_correct_first": sum(
                    r["exact"][3] and r["available"][4] for r in subset
                ),
                "following_named_pairs": dict(
                    collections.Counter(
                        " ".join(r["following_named"]) or "-" for r in subset
                    )
                ),
            }
        for control in ["exact", "scan"]:
            for suffix in ["", "_skip_waw"]:
                key = control + "_ruby_prior" + suffix
                variants = collections.Counter(r.get(key) for r in group if key in r)
                result[key] = {
                    "selected": sum(variants.values()),
                    "القوة": variants["القوة"],
                    "القوه": variants["القوه"],
                    "القوّة": variants["القوّة"],
                }
    return result


groups = {
    "all": rows,
    "first_all_copies": list(only_first(rows)),
    "first_main_representative": list(
        only_first(r for r in rows if r["family_representative"])
    ),
    "all_new_families": [r for r in rows if not r["old_family"]],
    "first_new_families": list(only_first(r for r in rows if not r["old_family"])),
    "first_new_main_representative": list(
        only_first(
            r for r in rows if not r["old_family"] and r["family_representative"]
        )
    ),
    "first_outside_known_windows": list(
        only_first(r for r in rows if r["old_family"] and not r["old_window"])
    ),
    "first_main_outside_known_windows": list(
        only_first(
            r
            for r in rows
            if r["old_family"] and not r["old_window"] and r["family_representative"]
        )
    ),
    "first_outside_known_nonoverlapping": list(
        only_first(r for r in rows if r["old_family"] and not r["overlap_window"])
    ),
    "first_sites_outside_windows": [
        r for r in only_first(rows) if r["old_family"] and not r["old_window"]
    ],
}
assert checked_windows == sum(map(len, window_checks.values()))
summary = {
    "coverage": coverage,
    "window_coordinate_checks": checked_windows,
    "excluded_family": discovery,
    "old_families": len(old_families),
    "groups": {},
}
for key, group in groups.items():
    summary["groups"][key] = {
        author: {
            LABEL[rule]: count_group(
                [
                    r
                    for r in group
                    if r["author"] == author and r["type"] == LABEL[rule]
                ],
                rule,
            )
            for rule in RULES
        }
        for author in ["BB", "BH"]
    }
(OUT / "summary.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
)
with (OUT / "starts.jsonl").open("w") as handle:
    for row in rows:
        print(json.dumps(row, ensure_ascii=False), file=handle)
print(
    "coverage",
    coverage,
    "starts",
    len(rows),
    "original alignment failures",
    sum(not r["original_alignment"] for r in rows),
)
