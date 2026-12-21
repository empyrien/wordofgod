"""Reproduce the pinned comparison of definite written forms."""

from collections import Counter, defaultdict
from csv import DictReader, DictWriter
from itertools import product
from math import comb
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
COLLECTION = Path(sys.argv[1])
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "partial-inventory"))
import inventory  # noqa: E402

OUT = Path(sys.argv[2])
OUT.mkdir(exist_ok=True, parents=True)
LETTERS = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VALUES = dict(
    zip(LETTERS, [*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100), 1000])
)
EXAMPLE = ("الياقوت", "الناسوت")
KNOWN = {"BH00007", "BH00004", "BH00648"}
with (ROOT / "text-families/components.csv").open() as file:
    FAMILIES = {r["pin"]: r["main"] for r in DictReader(file)}
OMIT = {FAMILIES[pin] for pin in KNOWN}
with (ROOT / "four-realms/windows.csv").open() as file:
    OLD_FAMILIES = {FAMILIES[row["pin"]] for row in DictReader(file)}
KNOWN_FAMILIES = OLD_FAMILIES | OMIT


def noun(token):
    if token.startswith(("وال", "فال")):
        token = token[1:]
    if token.startswith("ال") and len(token) > 2 and VALUES.keys() >= set(token):
        return token
    return ""


def value(word):
    return sum(VALUES[letter] for letter in word)


def frame(word):
    if len(word) == 7 and word[3] == "ا":
        return word[3] + word[5:7]
    return ""


def variable(word):
    return word[2], word[4]


def alternate(a, b):
    return (
        b
        and frame(a) == frame(b)
        and all(x != y for x, y in zip(variable(a), variable(b)))
    )


def records():
    for pin, meta, raw in inventory.records(COLLECTION):
        yield pin, FAMILIES[pin], inventory.paragraphs(raw)


def paragraphs(pars):
    for p, paragraph in enumerate(pars, 1):
        tokens = inventory.normalize(paragraph).split()
        nouns = [noun(t) for t in tokens]
        yield p, tokens, nouns


def write_csv(name, rows):
    if rows:
        with (OUT / name).open("w", newline="") as file:
            wr = DictWriter(file, fieldnames=list(rows[0]))
            wr.writeheader()
            wr.writerows(rows)


def counts(rows):
    return {
        "starts": len(rows),
        "numeric_correct": sum(row["actual"] == row["numeric"] for row in rows),
        "frequency_correct": sum(row["actual"] == row["frequency"] for row in rows),
        "absent": sum(row["actual"] == "" for row in rows),
        "different_predictions": sum(
            row["numeric"] != row["frequency"] for row in rows
        ),
        "multiple_candidates": sum(row["candidate_count"] > 1 for row in rows),
        "unseen_alternatives": sum(row["unseen"] for row in rows),
        "wins": sum(
            row["actual"] == row["numeric"] != row["frequency"] for row in rows
        ),
        "losses": sum(
            row["actual"] == row["frequency"] != row["numeric"] for row in rows
        ),
        "correct_pairs": sorted(
            {
                tuple(sorted((row["start"], row["numeric"])))
                for row in rows
                if row["actual"] == row["numeric"]
            }
        ),
    }


def first_by_family(rows):
    found = set()
    for row in sorted(
        rows,
        key=lambda r: (
            r["pin"] != r["family"],
            r["pin"],
            r["paragraph"],
            r["position"],
        ),
    ):
        if row["family"] not in found:
            found.add(row["family"])
            yield row


def context(tokens, start, hit):
    return " ".join(tokens[max(0, min(start, hit) - 12) : max(start, hit) + 13])


lex = {"BB": defaultdict(set), "BH": defaultdict(set)}
witness_lex = {"BB": defaultdict(set), "BH": defaultdict(set)}
corpus = Counter()
specific = []
transfer = []
bh_paragraphs = []
for pin, family, pars in records():
    author = pin[:2]
    representative = pin == family
    corpus[(author, "all")] += 1
    if representative:
        corpus[(author, "representative")] += 1
    for p, tokens, nouns in paragraphs(pars):
        forms = set(nouns) - {""}
        for word in forms:
            witness_lex[author][word].add(family)
            if representative:
                lex[author][word].add(family)
        if author == "BH":
            for i, start in enumerate(nouns):
                if (
                    frame(start)
                    and start not in EXAMPLE
                    and representative
                    and family not in OMIT
                ):
                    bh_paragraphs.append((pin, family, p, i, tokens, nouns))
        for i, start in enumerate(nouns):
            if start not in EXAMPLE:
                continue
            j = EXAMPLE.index(start)
            step = -1 if j else 1
            for pattern in ("same frame", "ending only"):
                hit = next(
                    (
                        k
                        for k in range(i + step, i + 20 * step, step)
                        if 0 <= k < len(nouns)
                        and nouns[k]
                        and nouns[k] != start
                        and (
                            frame(nouns[k]) == "اوت"
                            if pattern == "same frame"
                            else nouns[k].endswith("وت")
                        )
                    ),
                    None,
                )
                actual = nouns[hit] if hit is not None else ""
                specific.append(
                    dict(
                        pin=pin,
                        family=family,
                        paragraph=p,
                        position=i + 1,
                        direction="left" if j else "right",
                        pattern=pattern,
                        known=family in KNOWN_FAMILIES,
                        representative=representative,
                        start=start,
                        target=EXAMPLE[1 - j],
                        actual=actual,
                        distance=abs(hit - i) if hit is not None else "",
                        context=context(tokens, i, hit if hit is not None else i),
                    )
                )

bab = lex["BB"]
by_frame = defaultdict(list)
for w in bab.keys() - set(EXAMPLE):
    if frame(w):
        by_frame[frame(w)].append(w)
predictions = {}
candidates = []
for words in by_frame.values():
    for source in sorted(words):
        eligible = sorted(
            (w for w in words if alternate(source, w)), key=lambda w: (-len(bab[w]), w)
        )
        numeric = [w for w in eligible if value(source) == value(w)]
        if len(numeric) == 1:
            predictions[source] = (numeric[0], eligible[0], len(eligible))
        candidates.append(
            dict(
                start=source,
                families=len(bab[source]),
                frame=frame(source),
                variable_sum=sum(VALUES[a] for a in variable(source)),
                value=value(source),
                alternatives=" ".join(eligible),
                frequency=eligible[0] if eligible else "",
                numeric_options=" ".join(numeric),
            )
        )

for pin, family, p, i, tokens, nouns in bh_paragraphs:
    start = nouns[i]
    if start not in predictions:
        continue
    numeric, frequency, candidate_count = predictions[start]
    hit = next(
        (
            k
            for k in range(i + 1, min(i + 20, len(nouns)))
            if alternate(start, nouns[k])
        ),
        None,
    )
    actual = nouns[hit] if hit is not None else ""
    transfer.append(
        dict(
            pin=pin,
            family=family,
            paragraph=p,
            position=i + 1,
            start=start,
            numeric=numeric,
            frequency=frequency,
            candidate_count=candidate_count,
            variable_sum=sum(VALUES[a] for a in variable(start)),
            actual=actual,
            unseen=bool(actual and actual not in bab),
            distance=hit - i if hit is not None else "",
            context=context(tokens, i, hit if hit is not None else i),
        )
    )

first = list(first_by_family(transfer))
summary = {
    "corpus": {f"{k[0]} {k[1]}": v for k, v in sorted(corpus.items())},
    "known_pins": sorted(KNOWN),
    "old_list_families": sorted(OLD_FAMILIES),
    "excluded_families": sorted(OMIT),
}
for label, vocabulary in [
    ("main representatives", lex),
    ("all witnesses", witness_lex),
]:
    dictionary = {}
    for author, words in vocabulary.items():
        total = sorted(w for w in words if value(w) == 548)
        dictionary[author] = {
            "distinct_definites": len(words),
            "548": total,
            "548_five_letters_after_article": [w for w in total if len(w) == 7],
            "original_frame": sorted(w for w in words if frame(w) == "اوت"),
            "original_frame_548": [w for w in total if frame(w) == "اوت"],
            "ending_only": sorted(w for w in words if w.endswith("وت")),
            "ending_only_548": [w for w in total if w.endswith("وت")],
        }
    summary[label] = dictionary
summary["ordered_110"] = [
    "".join(x) for x in product(LETTERS, repeat=2) if sum(VALUES[a] for a in x) == 110
]
summary["training"] = {
    "source_forms": len(candidates),
    "source_forms_110": sum(r["variable_sum"] == 110 for r in candidates),
    "eligible": sum(bool(r["alternatives"]) for r in candidates),
    "unique": len(predictions),
    "unique_110": sum(
        r["variable_sum"] == 110 and r["start"] in predictions for r in candidates
    ),
    "multiple_alternatives": sum(c > 1 for _, _, c in predictions.values()),
    "different_predictions": sum(a != b for a, b, _ in predictions.values()),
    "ambiguous_numeric": sum(len(r["numeric_options"].split()) > 1 for r in candidates),
}
summary["transfer_all"] = counts(transfer)
summary["transfer_first"] = counts(first)
summary["transfer_all_110"] = counts([r for r in transfer if r["variable_sum"] == 110])
summary["transfer_first_110"] = counts([r for r in first if r["variable_sum"] == 110])
w, losses = summary["transfer_first"]["wins"], summary["transfer_first"]["losses"]
summary["transfer_first"]["one_sided_p"] = sum(
    comb(w + losses, k) for k in range(w, w + losses + 1)
) / 2 ** (w + losses)
specific_groups = defaultdict(list)
for row in specific:
    scope = "known" if row["known"] else "other"
    witness = "representatives" if row["representative"] else "nonrepresentatives"
    kind = f"{scope} {witness}"
    specific_groups[(row["pin"][:2], kind, row["direction"], row["pattern"])].append(
        row
    )
summary["specific"] = {}
for key, rows in sorted(specific_groups.items()):
    mini = []
    for selection in (rows, list(first_by_family(rows))):
        mini.append(
            dict(
                starts=len(selection),
                hits=sum(r["actual"] == r["target"] for r in selection),
                absent=sum(r["actual"] == "" for r in selection),
                rivals=dict(
                    Counter(
                        r["actual"]
                        for r in selection
                        if r["actual"] and r["actual"] != r["target"]
                    )
                ),
            )
        )
    summary["specific"][" / ".join(key)] = dict(all=mini[0], first=mini[1])

write_csv(
    "specific.csv",
    sorted(
        specific, key=lambda r: (r["pin"], r["paragraph"], r["position"], r["pattern"])
    ),
)
write_csv(
    "transfer.csv",
    sorted(transfer, key=lambda r: (r["pin"], r["paragraph"], r["position"])),
)
write_csv("transfer-first.csv", first)
write_csv("bab-lexicon.csv", sorted(candidates, key=lambda r: r["start"]))
(OUT / "counts.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
)
