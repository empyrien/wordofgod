"""Find paragraphs backwards from an attested joined or separate expression for 'those who'."""

from collections import Counter, defaultdict
from math import gcd
from pathlib import Path
import sys

from blind import pack, shuffled
from birdsong import eligible, represent
from nineteen import closure, unique, twelves, AUTHORS
from residue import cuts, positions
from sample_texts import source_map, firsts, records, paras, vocab, lang, write, tag, table

SEEDS = {"BH00084": 1691, "BH00941": 614}
FOCAL = 26
KEY = 836


def endings(words):
    for i, w in enumerate(words):
        if w == "الذينهم":
            yield i, 1
        if w == "هم" and i and words[i - 1] == "الذين":
            yield i, 2


def selection(values, end, width):
    """Start fixed. Intervals have zero-based start and exclusive end."""
    if len(values) < 57:
        return "short", [], 0, 0
    if min(values[:57]) <= 0:
        return "unknown", [], 0, 0
    left = cuts(values[:19])
    mid = cuts(values[19:38])
    if len(mid) != 1 or mid[0] != (end - 19 - width, end - 19, KEY):
        return "other", [], 0, 0
    if len(left) != 1:
        return "middle", [], 0, 0
    a, b = left[0][2], mid[0][2]
    u = gcd(a, b)
    segments = left + mid
    target = closure(a, b)
    if target <= 0:
        return "unit", segments, u, 0
    choices, n = unique(values[38:57])
    if target not in choices:
        return "no-third", segments, u, n
    return "hit", segments + [choices[target]], u, n


def swap(values, k, width):
    assert sum(values[k - width + 1 : k + 1]) == KEY
    other = values[: k - width + 1] + ([KEY] if width == 2 else [791, 45]) + values[k + 1 :]
    return other, k + 3 - width * 2, 3 - width


def changed(values, k, width, start):
    other, newend, newlen = swap(values, k, width)
    fixed = selection(other[start : start + 57], newend - start + 1, newlen)
    altstart = newend + 1 - FOCAL
    aligned = (
        selection(other[altstart : altstart + 57], FOCAL, newlen)
        if altstart >= 0
        else ("short", [], 0, 0)
    )

    def describe(x):
        return x[0], len(positions(x[1], 0)) if x[0] == "hit" else ""

    return [*describe(fixed), *describe(aligned)]


def choose(raw, out, private, pool):
    tasks = defaultdict(list)
    examples = []
    selected = set()
    tally = Counter()
    for _, rank, panel, pin, j, first, segments, next_check in sorted(pool):
        if pin in selected or tally[panel] >= 4:
            continue
        tally[panel] += 1
        selected.add(pin)
        item = "A" + panel + str(tally[panel])
        more = next_check if len(next_check) == 1 else []
        full = segments + more
        examples.append([item, panel, pin, j, first, represent(full), rank])
        random = ()
        last = ()
        for stage, n in [("anchorshort", 2), ("anchorlong", 3), ("anchorextra", 4)]:
            if n > len(full):
                continue
            current = positions(full[:n], 0)
            random += shuffled(current[len(last) :], item + str(n))
            last = current
            for key, pos in [
                ("main", current),
                ("minus", positions(full[:n], -1)),
                ("plus", positions(full[:n], 1)),
                ("random", random),
                ("prose", tuple(range(1, len(current) + 1))),
            ]:
                tasks[stage].append((item, item, key, pin, tuple(first + i - 1 for i in pos)))
    write(out, "anchor-chosen", "item author pin paragraph first cuts priority", examples)
    for name, cards in tasks.items():
        pack(raw, out, private, name, cards, 6)


def run(raw, out, private):
    src = source_map(raw, set(SEEDS))
    copies = set()
    for p, t in SEEDS.items():
        copies.update(twelves(src[p][1][t - 1 : t - 1 + 57]))
    past = {(r["pin"], int(r["first"])) for r in table(out, "nineteen-sites")}
    forms, v = vocab(raw)
    needed = {w: v[n] for n, w in forms.items() if w in ("الذين", "هم", "الذينهم")}
    assert needed == {"الذينهم": 836, "هم": 45, "الذين": 791}, needed
    count = defaultdict(Counter)
    rows = []
    queue = []
    for author in AUTHORS:
        allowed = firsts(raw, author)
        for p, fam, _, end, seq in records(raw, (author,)):
            if p not in allowed:
                continue
            group = "seed" if fam in SEEDS else author
            for j, off, part in paras(end, seq):
                letters = [forms[i] for i in part]
                addresses = list(endings(letters))
                if not addresses:
                    continue
                label = lang(letters)
                vals = [v[n] for n in part]
                for k, width in addresses:
                    for slot in range(25, 34):
                        a = k + 1 - slot
                        scope = count[group, slot]
                        scope["occurrences"] += 1
                        if a < 0 or a + 57 > len(part):
                            continue
                        first = a + off + 1
                        scope["room"] += 1
                        status, spec, u, n = selection(vals[a : a + 57], slot, width)
                        scope[status] += 1
                        remain = ""
                        if status == "hit":
                            remain = len(positions(spec, 0))
                            scope["strict"] += int(n == 1)
                            scope["fortynine"] += int(remain == 49)
                        if slot != FOCAL:
                            continue
                        duplicate = int(not copies.isdisjoint(twelves(part[a : a + 57])))
                        exposed = int(
                            label in ("ar", "fa")
                            and (a % 57 == 0 or letters[a : a + 2] == ["ان", "يا"])
                        )
                        met = int((p, first) in past)
                        if status == "hit":
                            assert met == exposed
                        next_cuts = []
                        howmany = ""
                        if (
                            status == "hit"
                            and a + 76 <= len(part)
                            and min(vals[a + 57 : a + 76]) > 0
                        ):
                            next_cuts = eligible(vals[a + 57 : a + 76], u)
                            howmany = len(next_cuts)
                        if (
                            status == "hit"
                            and group != "seed"
                            and not (duplicate or exposed or met)
                            and label in ("ar", "fa")
                        ):
                            rank = tag(f"anchor26/{p}/{j}/{first}")
                            queue.append(
                                (int(remain != 49), rank, author, p, j, first, spec, next_cuts)
                            )
                        rows.append(
                            [
                                group,
                                p,
                                j,
                                first,
                                label,
                                width,
                                exposed,
                                met,
                                duplicate,
                                status,
                                u,
                                represent(spec),
                                n,
                                remain,
                                howmany,
                                represent(next_cuts),
                                *changed(vals, k, width, a),
                            ]
                        )
    fields = "occurrences room unknown other middle unit no-third hit strict fortynine"
    write(
        out,
        "anchor-summary",
        "author slot " + fields,
        [[*k, *[s[x] for x in fields.split()]] for k, s in sorted(count.items())],
    )
    write(
        out,
        "anchor-marks",
        "group pin paragraph first lang width exposed prior_match copy status unit cuts third_choices kept next alternatives swap_same swap_kept swap_aligned aligned_kept",
        rows,
    )
    print([r[:16] for r in rows if r[9] == "hit"][:8])
    print("Qualifying new readings", len(queue))
    choose(raw, out, private, queue)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
