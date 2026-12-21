"""Repeat the local source audit with four single-yāʾ spellings. See spelling-scope.md."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from variants import adjusted, contexts, corpus, source, study, target_key

BOOK = "BB00003"
TESTS = ("qad", "same", "any")


def respell(paragraphs):
    result = {n: words[:] for n, words in paragraphs.items()}
    for n in (552, 602):
        words = result[n]
        indices = [i for i, w in enumerate(words) if w == "شييء"][:2]
        assert len(indices) == 2
        for i in indices:
            assert words[i-1] == "كل"
            words[i] = "شيء"
    return result


def difference(before, after):
    a, b = contexts(before), contexts(after)
    return {target_key(row) for row in (a-b).keys() | (b-a).keys()}


def targets(args, wanted):
    windows = {}
    order = {}
    works = inspected = 0
    for index, (g, k, ps, _) in enumerate(study.j.records(args)):
        if g == "BB":
            order[k] = index
        if not study.trial(g, k):
            continue
        works += 1
        for n, words in ps.items():
            for i, width, tail, side, prev in study.slots(words):
                inspected += 1
                if (tail, side) in wanted:
                    loc = k, study.j.position(n, i), width
                    assert loc not in windows
                    windows[loc] = tail, side, prev, words[i]
    assert works == 7237 and len(order) == 651 and inspected == 253453
    return order, windows


def substitute(data, order, wanted, changed):
    # Retain all unaffected source paragraphs, including those in this book.
    # Original donor order is relevant to the example citation, not to the mode.
    def keep(row):
        return row[0] != BOOK or int(row[3].split(".")[0]) not in changed

    def rank(row):
        return (order[row[0]], *map(int, row[3].split(".")))

    out = {key: [r for r in rows if keep(r)] for key, rows in data.items() if key[0] == "BB"}
    out.update({key: rows for key, rows in data.items() if key[0] != "BB"})
    for n, words in changed.items():
        for i, _, tail, side, prev in study.slots(words):
            if (tail, study.FLIP[side]) in wanted or (tail, side) in wanted:
                row = BOOK, prev, words[i], study.j.position(n, i)
                out.setdefault(("BB", tail, side), []).append(row)
    for key, rows in out.items():
        if key[0] == "BB":
            rows.sort(key=rank)
    return out


def predictions(windows, data, fallback):
    out = {}
    for loc, (tail, side, left, _) in windows.items():
        for row in study.proposals(loc[0], tail, side, left, data, fallback):
            if row["source"] != "BB" or row["test"] not in TESTS:
                continue
            key = (*loc, row["test"])
            assert key not in out
            out[key] = (study.form(row["short"], side), row["ordinary"], row["opposite"],
                        str(row["support"]), str(row["options"]), row["example"])
    return out


def open_controls(windows, data, fallback):
    # Also expose otherwise unreported control words when the spelling rule abstains.
    result = {}
    for loc, (tail, side, prev, _) in windows.items():
        source = data.get(("BB", tail, study.FLIP[side]), ())
        words = [word for _, _, word, _ in source]
        ordinary, _ = study.control(data, fallback, tail, side, prev)
        result[loc] = (ordinary, study.j.mode(Counter(words)))
    return result


def archived(windows):
    out = {}
    for row in study.j.saved_zip(study.HOME / "pair-guesses.csv.gz"):
        loc = row["id"], row["at"], int(row["width"])
        if loc in windows and row["source"] == "BB" and row["test"] in TESTS:
            out[(*loc, row["test"])] = tuple(row[k] for k in (
                "guess", "ordinary", "opposite", "support", "options", "example"))
    return out


def report(label, active, before, after, windows):
    locs = {loc for loc, v in windows.items() if v[:2] in active}
    changed = {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}
    assert all(k[:3] in locs for k in changed)
    added = after.keys() - before.keys()
    lost = before.keys() - after.keys()
    switched = {k for k in before.keys() & after.keys() if before[k][0] != after[k][0]}
    # Count one record per original test and window. Keep the three tests separate below.
    def tally(keys):
        return "/".join(str(sum(k[-1] == test for k in keys)) for test in TESTS)

    print(label, len(active), len(locs), tally(added), tally(lost), tally(switched),
          tally(changed - added - lost - switched), sep=" | ")
    return changed


def main(args):
    original = source(args.base, corpus.OLD)
    assert original == source(args.update, corpus.NEW)
    versions = [respell(adjusted(original, mask)) for mask in range(16)]
    affected = [difference(original, versions[0])] + [difference(versions[0], v) for v in versions[1:]]
    wanted = set().union(*affected)
    order, windows = targets(args, wanted)
    data, fallback = study.train(args, wanted)
    rebuilt = substitute(data, order, wanted, original)
    assert data == rebuilt
    baseline = predictions(windows, data, fallback)
    assert archived(windows) == baseline
    tables = [substitute(data, order, wanted, version) for version in versions]
    runs = [predictions(windows, t, fallback) for t in tables]
    original_controls = open_controls(windows, data, fallback)
    controls = [open_controls(windows, t, fallback) for t in tables]
    print("All 7,237 eligible works screened. Original proposals checked against the frozen file.")
    print("Counts by trial are after qad / same preceding word / unrestricted preceding word.")
    print("Contrast | context keys | target windows | new | lost | changed word | other row change")
    for i, keys in enumerate(affected):
        label = "".join(str(b+1) for b in range(4) if i & (1 << b)) or "spelling only"
        report(label, keys, runs[0] if i else baseline, runs[i], windows)
    print("Distinct targets across all contrasts. Position, width, previous word, [answer], visible ending.")
    print("Columns per proposal: forecast, ordinary, opposite, support, options, first example.")
    print("A dash means no proposal. S is the spelling change alone. Digits indicate additional edits.")
    for loc, (tail, side, prev, actual) in sorted(windows.items()):
        print(*loc, prev, "[" + actual + "]", tail + side)
        if (*loc, "any") not in baseline and all((*loc, "any") not in run for run in runs):
            standalones = sorted({ctrl[loc] for ctrl in controls})
            print("  No unrestricted spelling proposal. Separate ordinary and unrestricted opposite controls.")
            print("  original", *original_controls[loc], "variants", *(" ".join(x) for x in standalones))
        for test in TESTS:
            key = (*loc, test)
            versions_at_site = defaultdict(list)
            for i, run in enumerate(runs):
                label = "".join(str(b+1) for b in range(4) if i & (1 << b)) or "S"
                versions_at_site[run.get(key)].append(label)
            if key not in baseline and set(versions_at_site) == {None}:
                continue
            print(" ", test, "original", *baseline.get(key, ("—",)))
            for row, labels in versions_at_site.items():
                print(" ", test, "all variants" if len(labels) == 16 else ",".join(labels),
                      *(row or ("—",)))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to run this audit")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("update", type=Path)
    main(parser.parse_args())
