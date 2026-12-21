"""Audit manuscript alternatives by intersecting changed n-grams with corpus windows."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from argparse import ArgumentParser
import json
import sys

REFERENCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REFERENCE))
import pairs  # noqa: E402

ALTERATIONS = {
    "A": (552, "بقدرتك", "قبل ذلك"),
    "B": (552, "و امسكت كل", "و امسكت خلق كل"),
    "C": (601, "مرتفعا يتخذ", "مرتفعا لم يتخذ"),
    "D": (602, "قد خلق كل", "فخلق كل"),
}
FLIP = {"ك": "ه", "ه": "ك"}
SCENARIOS = ["".join(c) for n in range(5) for c in combinations(ALTERATIONS, n)]


def windows(words):
    # In each n-gram the first two tokens are the visible left word and
    # hidden word. Width is implicit in the complete right tuple.
    for left_offset, first in enumerate(words):
        for size in (4, 5):
            end = left_offset + size - 1
            if end >= len(words):
                break
            terminal = words[end]
            if len(terminal) >= 4 and terminal[-1] in FLIP:
                yield left_offset + 2, (first, words[left_offset + 1], tuple(words[left_offset + 2:end + 1]))


def reverse(right):
    return (*right[:-1], right[-1][:-1] + FLIP[right[-1][-1]])


def variant(original, edits, spelling):
    changed = {n: " ".join(w) for n, w in original.items()}
    if spelling:
        for n in (552, 602):
            assert changed[n].split().count("شييء") >= 2
            changed[n] = changed[n].replace("شييء", "شيء", 2)
    for edit in edits:
        n, earlier, later = ALTERATIONS[edit]
        padded = f" {changed[n]} "
        assert padded.count(f" {earlier} ") == 1
        changed[n] = padded.replace(f" {earlier} ", f" {later} ").strip()
    return {n: text.split() for n, text in changed.items()}


def contextual_counts(paragraphs):
    return Counter((n, payload) for n, words in paragraphs.items() for _, payload in windows(words))


def difference(before, after):
    old, new = contextual_counts(before), contextual_counts(after)
    return old - new, new - old


def read_ledger():
    rows = pairs.j.saved_zip(REFERENCE / "pair-guesses.csv.gz")
    answers = pairs.j.saved_zip(REFERENCE / "pair-answers.csv.gz")
    ledger = defaultdict(dict)
    summary = defaultdict(list)
    for row, answer in zip(rows, answers, strict=True):
        identity = tuple(row[k] for k in ("id", "at", "width"))
        assert all(row[k] == answer[k] for k in ("id", "at", "width", "test", "source"))
        row.update(actual=answer["actual"])
        summary[row["source"], row["test"]].append(row)
        if row["source"] == "BB":
            assert row["test"] not in ledger[identity]
            ledger[identity][row["test"]] = row
    review = {}
    for (source, test), rows in summary.items():
        local = {}
        for row in rows:
            local.setdefault((row["mask"], row["actual"]), row)
        review[f"{source}/{test}"] = {
            "all": scores(rows),
            "strict": scores([r for r in rows if r["strict"] == "1"]),
            "local": scores(local.values()),
        }
    return ledger, review


def scores(rows):
    return dict(n=len(rows), **{name: sum(r[name] == r["actual"] for r in rows)
                             for name in ("guess", "ordinary", "opposite")})


def winner(frequencies):
    return min(frequencies, key=lambda w: (-frequencies[w], w)) if frequencies else "—"


def candidates(pool, side):
    """Fit the automatic word and opposite control on one source selection."""
    freqs = Counter(word for _, word, _ in pool)
    eligible = Counter()
    first = {}
    for _, word, position in pool:
        if (side == "ك" and len(word) == 3) or (side == "ه" and len(word) == 4 and word.endswith("ت")):
            stem = word if side == "ك" else word[:-1]
            eligible[stem] += 1
            first.setdefault(stem, position)
    stem = winner(eligible)
    if not eligible:
        return {"guess": None, "support": 0, "options": 0, "example": None, "opposite": winner(freqs)}
    return {
        "guess": stem + ("ت" if side == "ك" else ""), "support": eligible[stem],
        "options": len(eligible), "example": first[stem], "opposite": winner(freqs),
    }


def ordinary_word(right, left, training, generic):
    exact = training[right]
    for words, label in [
        ([word for prev, word in exact if prev == left], "both"),
        ([word for _, word in exact], "right"),
        (generic[left, right[0]], "one"),
        (generic[None, right[0]], "next"),
    ]:
        if words:
            return winner(Counter(words)), label
    return "—", "absent"


def lookup(contexts):
    return {reverse(payload[2]) for delta in contexts for (_, payload) in delta}


def main(args):
    ledger, review = read_ledger()
    for group, record, paragraphs, _ in pairs.j.records(args):
        if record == "BB00003":
            manuscript = {n: paragraphs[n] for n in (552, 601, 602)}
            break
    versions = {(s, a): variant(manuscript, a, s) for s in (False, True) for a in SCENARIOS}
    experiments = {(s, a): difference(versions[s, ""], versions[s, a])
                   for s in (False, True) for a in SCENARIOS if a}
    experiments[True, "spelling"] = difference(versions[False, ""], versions[True, ""])
    queried = set().union(*(lookup(delta) for delta in experiments.values()))
    donor_keys = {reverse(right) for right in queried}
    firsts = {right[0] for right in queried}

    targets, donors, training, generic = (defaultdict(list) for _ in range(4))
    partition = Counter()
    bb_order = {}
    target_windows = 0
    for group, record, paragraphs, _ in pairs.j.records(args):
        tag = "LOO" if pairs.trial(group, record) else pairs.school(group)
        if tag is None:
            continue
        partition[tag] += 1
        for n, words in paragraphs.items():
            if tag == "BB":
                bb_order[record, n] = len(bb_order)
            if record == "BB00003" and n in manuscript:
                continue
            if tag == "BH":
                for x in range(len(words) - 1):
                    first = words[x + 1]
                    if first in firsts:
                        generic[None, first].append(words[x])
                        if x:
                            generic[words[x - 1], first].append(words[x])
            for at, (left, word, right) in windows(words):
                if tag == "LOO":
                    target_windows += 1
                    if right in queried:
                        targets[right].append((record, f"{n}.{at}", left, word))
                if tag == "BB" and right in donor_keys:
                    donors[right].append((record, n, at, left, word))
                if tag == "BH" and right in queried:
                    training[right].append((left, word))

    def add_manuscript(paragraphs):
        complete = {right: pool.copy() for right, pool in donors.items()}
        for n, words in paragraphs.items():
            for at, (left, word, right) in windows(words):
                if right in donor_keys:
                    complete.setdefault(right, []).append(("BB00003", n, at, left, word))
        # The archive takes the earliest stored donor. Verify the original
        # order against its example field below before using this for edits.
        # Preserve original cross-work donor order from corpus iteration.
        for right, pool in complete.items():
            complete[right] = sorted(pool, key=lambda p: (bb_order[p[0], p[1]], p[2]))
        return complete

    pools = {key: add_manuscript(para) for key, para in versions.items()}

    def evaluate(version, right, left, same):
        pool = ((a, word, f"{record}.{n}.{at}") for record, n, at, a, word in pools[version].get(reverse(right), ())
                if not same or a == left)
        return candidates(tuple(pool), right[-1][-1])

    reached_union = defaultdict(set)
    union = defaultdict(lambda: [set(), set()])
    visible_union = defaultdict(set)
    report = {}
    for (spelling, label), delta in experiments.items():
        keys = lookup(delta)
        reached = {}
        before = (False, "") if label == "spelling" else (spelling, "")
        after = (True, "") if label == "spelling" else (spelling, label)
        namespace = "spelling_only" if label == "spelling" else ("single_ya" if spelling else "inventory")
        union[namespace][0].update(delta[0])
        union[namespace][1].update(delta[1])
        visible_union[namespace].update(keys)
        for right in sorted(keys):
            for record, at, left, actual in targets[right]:
                row_key = (record, at, str(len(right)))
                reached_union[namespace].add(row_key)
                comparison = {}
                for test, same in (("same", True), ("any", False)):
                    old = evaluate(before, right, left, same)
                    new = evaluate(after, right, left, same)
                    if not before[0]:
                        archived = ledger.get(row_key, {}).get(test)
                        assert (archived is None) == (old["guess"] is None), (row_key, test, old, archived)
                        if archived:
                            for field in old:
                                assert str(old[field]) == archived[field], (row_key, test, field, old, archived)
                            assert ordinary_word(right, left, training, generic) == (archived["ordinary"], archived["backoff"])
                            assert archived["actual"] == actual
                    comparison[test] = {"before": old, "after": new}
                    if same and left == "قد":
                        comparison["qad"] = comparison[test]
                reached[row_key] = {
                    "record": record, "at": at, "right": right, "left": left, "actual": actual,
                    "ordinary": ordinary_word(right, left, training, generic),
                    "comparison": comparison,
                }
        changes = Counter()
        for row in reached.values():
            actual = row["actual"]
            for test, comparison in row["comparison"].items():
                old, new = comparison["before"], comparison["after"]
                changes[test + "_new"] += old["guess"] is None and new["guess"] is not None
                changes[test + "_lost"] += old["guess"] is not None and new["guess"] is None
                changes[test + "_selected_changed"] += old["guess"] is not None and new["guess"] is not None and old["guess"] != new["guess"]
                changes[test + "_support_changed"] += old["support"] != new["support"]
                changes[test + "_opposite_changed"] += old["opposite"] != new["opposite"]
                changes[test + "_opposite_old_hits_raw"] += old["opposite"] == actual
                changes[test + "_opposite_new_hits_raw"] += new["opposite"] == actual
                changes[test + "_old_hits"] += old["guess"] == actual
                changes[test + "_new_hits"] += new["guess"] == actual
        report[f"{namespace}/{label}"] = {
            "removed": delta[0].total(),
            "added": delta[1].total(),
            "removed_valid": valid(delta[0]),
            "added_valid": valid(delta[1]),
            "reached": len(reached),
            "rows": list(reached.values()),
            "removed_contexts": delta_rows(delta[0]),
            "added_contexts": delta_rows(delta[1]),
            "changes": changes,
        }
    totals = {
        namespace: dict(removed=len(old), added=len(new), unique=len(old | new),
                        removed_valid=valid(Counter(old)), added_valid=valid(Counter(new)),
                        reached=len(reached_union[namespace]),
                        distinct_visible_keys=len(visible_union[namespace]),
                        visible_keys_with_extra_ya=sum("شييء" in key for key in visible_union[namespace]))
        for namespace, (old, new) in union.items()
    }
    result = dict(partition=partition, target_windows=target_windows, union=totals,
                  archived=review, experiments=report)
    if args.detail:
        with args.detail.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(dict(partition=partition, target_windows=target_windows, union=totals), ensure_ascii=False, indent=2))
    for k, v in report.items():
        print(k, *(v[f] for f in ("removed", "added", "removed_valid", "added_valid", "reached")),
              {k: n for k, n in v["changes"].items() if n})


def delta_rows(contexts):
    return [dict(paragraph=paragraph, left=left, word=word, right=right, count=count)
            for (paragraph, (left, word, right)), count in sorted(contexts.items())]


def valid(contexts):
    return sum(count for (_, (_, word, right)), count in contexts.items()
               if (right[-1].endswith("ه") and len(word) == 3)
               or (right[-1].endswith("ك") and len(word) == 4 and word.endswith("ت")))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to run this audit")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("update", type=Path)
    parser.add_argument("--detail", type=Path, help="Optional new file with all local windows and controls")
    main(parser.parse_args())
