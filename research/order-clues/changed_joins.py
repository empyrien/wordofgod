"""Compare changed word windows against other text families. See joins-again-plan.md."""

from collections import Counter, defaultdict
from hashlib import sha256
import sys

from number_lookup import write
from read_screen import load
from read_streams import Book, all_docs, family

SIZES = (2, 3, 4)
AUTHORS = ("BB", "BH", "AB")
QUESTION = ("هل", "وهل")


def selections(cache, extra, ratings):
    rows = load(ratings)["rows"]
    pins = {row["pin"] for row in rows}
    books = {}
    for pin, paragraphs in all_docs(cache, extra):
        if pin in pins:
            assert pin not in books
            books[pin] = Book(pin, paragraphs)
            if books.keys() == pins:
                break

    pairs = defaultdict(dict)
    for row in rows:
        book = books[row["pin"]]
        words = book.take(i - 1 for i in row["positions"])
        left, right = row["left"], row["left"] + 15
        text = "{} [ {} ] {}".format(
            " ".join(words[:left]), " ".join(words[left:right]), " ".join(words[right:])
        ).strip()
        assert sha256(text.encode()).hexdigest() == row["digest"]
        kind, order = row["kind"].split("/")
        assert order not in pairs[row["origin"]]
        pairs[row["origin"]][order] = (kind, row, words[left:right])
    assert len(rows) == 60 and len(pairs) == 30
    return pairs


def targets(pairs):
    index = defaultdict(dict)
    reports = []
    for origin, versions in pairs.items():
        kind, intact, original = versions["intact"]
        swap_kind, swapped, alternative = versions["swap"]
        changed = {i for i in range(15) if original[i] != alternative[i]}
        assert changed == {i - 1 for i in swapped["moved"]} and len(changed) == 2
        assert kind == swap_kind and intact["pin"] == swapped["pin"]
        assert Counter(original) == Counter(alternative)
        own_family = family(intact["pin"])
        report = dict(
            origin=origin,
            kind=kind,
            pin=intact["pin"],
            family=own_family,
            start=intact["line_start"],
            stop=intact["line_end"],
            changed=[
                dict(position=i + 1, intact=original[i], swap=alternative[i])
                for i in sorted(changed)
            ],
            windows={},
        )
        for order, row, words in (("intact", intact, original), ("swap", swapped, alternative)):
            report[order] = dict(
                uid=row["uid"],
                ratings=[v["rating"] for v in row["readings"]],
                both_ge2=row["both_ge2"],
            )
            windows = {}
            for n in SIZES:
                windows[n] = []
                for i in range(16 - n):
                    covered = sorted(changed.intersection(range(i, i + n)))
                    if not covered:
                        continue
                    phrase = words[i : i + n]
                    support = index[phrase].setdefault(
                        own_family, {a: dict(count=0, locations=[]) for a in AUTHORS}
                    )
                    windows[n].append(
                        dict(
                            start=i + 1,
                            phrase=" ".join(phrase),
                            changed=[j + 1 for j in covered],
                            support=support,
                        )
                    )
            report["windows"][order] = windows
        reports.append(report)
    assert Counter(r["kind"] for r in reports) == {"ordinary": 12, "seven": 18}
    return index, reports


def question_match(pin, line, words, i, author, counts, examples):
    pos = next(
        (
            j
            for j in range(i + 2, min(i + 14, len(words) - 1))
            if words[j] == "لا" and words[j + 1].startswith("و") and len(words[j + 1]) >= 3
        ),
        None,
    )
    if pos is None:
        return
    citation = [pin, line, i + 1, pos + 1, words[pos + 1]]
    for group in (author, "BH00875") if pin == "BH00875" else (author,):
        count = counts[words[i]][group]
        count["possible"] += 1
        if words[pos + 1] == "ولوح":
            count["lawh"] += 1
        if words[pos + 1 : pos + 3] == ("ولوح", "محفوظ"):
            count["lawh_mahfuz"] += 1
    sample = examples[words[i]][author]
    if pin == "BH00875" or words[pos + 1] == "ولوح" or len(sample) < 6:
        sample.append(citation)


def scan(paths, index):
    prefixes = {phrase[:2] for phrase in index}
    counts = {
        q: {g: dict(possible=0, lawh=0, lawh_mahfuz=0) for g in (*AUTHORS, "BH00875")}
        for q in QUESTION
    }
    examples = {q: {a: [] for a in AUTHORS} for q in QUESTION}
    for pin, paragraphs in all_docs(*paths):
        author = pin[:2]
        if author not in AUTHORS:
            continue
        own_family = family(pin)
        for line, words in paragraphs:
            for i in range(len(words) - 1):
                if words[i] in QUESTION:
                    question_match(pin, line, words, i, author, counts, examples)
                if words[i : i + 2] not in prefixes:
                    continue
                for n in SIZES:
                    if i + n > len(words):
                        break
                    for excluded, sources in index.get(words[i : i + n], {}).items():
                        if own_family == excluded:
                            continue
                        witness = sources[author]
                        witness["count"] += 1
                        if len(witness["locations"]) < 3:
                            witness["locations"].append([pin, line, i + 1])
    combined = {
        g: {m: sum(counts[q][g][m] for q in QUESTION) for m in counts["هل"][g]}
        for g in (*AUTHORS, "BH00875")
    }
    return dict(counts=counts, combined=combined, examples=examples)


def summarize(reports):
    summary = {}
    for rec in reports:
        kind = rec["kind"]
        rec["scores"] = {}
        for author in (*AUTHORS, "all"):
            measures = {}
            for n in SIZES:
                by_order = {}
                for order in ("intact", "swap"):
                    windows = rec["windows"][order][n]
                    supported = [
                        w
                        for w in windows
                        if any(
                            r["count"] for a, r in w["support"].items() if author in (a, "all")
                        )
                    ]
                    covered = sorted({i for w in supported for i in w["changed"]})
                    by_order[order] = dict(
                        supported=len(supported),
                        changed_windows=len(windows),
                        changed_positions_covered=covered,
                        every_changed_word_covered=len(covered) == 2,
                    )
                measures[n] = by_order
                delta = by_order["intact"]["supported"] - by_order["swap"]["supported"]
                by_order["delta_intact_minus_swap"] = delta
                for label in (kind, "all"):
                    counts = (
                        summary.setdefault(label, {})
                        .setdefault(author, {})
                        .setdefault(
                            n,
                            dict(
                                intact_ahead=0,
                                swap_ahead=0,
                                ties=0,
                                intact_windows=0,
                                swap_windows=0,
                                changed_windows_each=0,
                                intact_any=0,
                                swap_any=0,
                                intact_every_changed_word=0,
                                swap_every_changed_word=0,
                            ),
                        )
                    )
                    counts[
                        "intact_ahead" if delta > 0 else "swap_ahead" if delta < 0 else "ties"
                    ] += 1
                    counts["changed_windows_each"] += by_order["intact"]["changed_windows"]
                    for order in ("intact", "swap"):
                        scores = by_order[order]
                        counts[order + "_windows"] += scores["supported"]
                        counts[order + "_any"] += int(scores["supported"] > 0)
                        counts[order + "_every_changed_word"] += int(
                            scores["every_changed_word_covered"]
                        )
            rec["scores"][author] = measures
    return summary


def analyze(cache, extra, ratings):
    index, reports = targets(selections(cache, extra, ratings))
    question = scan((cache, extra), index)
    return dict(
        method="A window counts once per marked occurrence if any different-family paragraph contains the exact normalized phrase. Locations are one-based paragraph and word, up to three per phrase, excluded family and author. Only the fifteen marked positions supply windows.",
        question_frame=dict(
            method="One to twelve intervening words before the first qualifying لا, followed by a word of at least three letters beginning with waw. All words must be in one paragraph.",
            **question,
        ),
        summary=summarize(reports),
        pairs=reports,
    )


if __name__ == "__main__":
    write(analyze(*sys.argv[1:4]), sys.argv[4])
