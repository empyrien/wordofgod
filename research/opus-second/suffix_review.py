"""Independently count the pronoun-like substitutions and search with one final link.

No import from study, rule or mechanics. Checks the shortcut against a fresh
unbounded search on the original discovery panel. See suffix-review-plan.md.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import json

from neighbors import table
from verify import Audit, lexical

ENDINGS = {"ك": "ه", "ه": "ك"}
THREE = {11, 16, 28}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def switch(word):
    return word[:-1] + ENDINGS[word[-1]] if word[-1] in ENDINGS else None


def group(letters):
    return "ك".translate(letters) == "ه".translate(letters)


def describe(audit, rows):
    # Iterating in catalogue panel order then offset gives a deterministic tie rank.
    occurrences, totals = defaultdict(set), Counter()
    for n, obj in enumerate(rows):
        p, r = obj["paragraph"], obj["run"]
        left = audit.rows[p][0] + r["start"]
        selected, changed = r["words"], r["changed"]
        here = Counter()
        for j, w in enumerate(selected):
            if not changed[j]:
                continue
            a, b = audit.names[audit.words[left+j]], audit.names[w]
            assert a != b
            lex = lexical(a, b)
            here["all"] += 1
            here["lexical"] += lex
            if switch(a) == b:
                here["link"] += 1
                here["k_to_h" if a[-1] == "ك" else "h_to_k"] += 1
                here["link_lexical"] += lex
                here["link_lexical_three"] += lex and len(a) == 3
        totals.update(here)
        totals["using_link"] += bool(here["link"])
        totals["using_lexical_link"] += bool(here["link_lexical"])
        for j in range(len(selected) - 3):
            if any(changed[j:j+4]):
                occurrences[tuple(selected[j:j+4])].add(n)
    remaining = set(range(len(rows)))
    removed = []
    for i in range(9):
        picked = max(occurrences.values(), key=lambda hits: len(hits & remaining))
        removed.append(len(remaining & picked))
        remaining.difference_update(picked)
    return dict(passages=len(rows), changes=dict(sorted(totals.items())),
                removed=removed, left=len(remaining))


def advance(sequence, possible, names, score, level):
    # For each last word, streak and exact set of lexical replacements keep the
    # highest score, most replacements, first start and first normalized spelling.
    states = {}
    for i, w in enumerate(sequence):
        v = possible.get(w)
        choices = (w,) if v is None else (w, v)
        following = {}
        for alt in choices:
            diff = alt != w
            text = names[alt]
            lex = diff and lexical(names[w], text)
            if lex:
                following[alt, True, 0, frozenset((alt,))] = (0, -1, i, (text,))
            for (prev, last, streak, used), (cost, changes, start, terms) in states.items():
                kept = 0 if diff else streak + (len(text) > 2)
                if kept >= 3:
                    continue
                changed = used
                if used is not None and lex:
                    changed = used.union((alt,))
                    if len(changed) >= 4:
                        changed = None
                candidate = (cost - (score(prev, alt) if last or diff else 0),
                             changes - diff, start, terms + (text,))
                key = (alt, diff, kept, changed)
                if key not in following or candidate < following[key]:
                    following[key] = candidate
            if lex and (alt, True, 0, None) in following:
                value = following[alt, True, 0, None]
                if -value[0] >= level:
                    return value
        states = following
    return None

def classify(audit, routes):
    """Take the first four shapes as an anchor and compare every full pattern."""
    def key(w):
        return w[:-1] + "ه" if w[-1] in ENDINGS else w
    codes = {key(w): n for n, w in enumerate(audit.names)}
    numbers = [codes[key(w)] for w in audit.names]
    pre, groups, typed, patterns = defaultdict(set), defaultdict(set), set(), {}
    for p, (_, _, _, words) in routes.items():
        row = tuple(audit.idx[w] for w in words)
        shapes = tuple(numbers[w] for w in row)
        pre[shapes[:4]].add((row, shapes))
        patterns[p] = row, shapes
    for a, b, r, *_ in audit.rows:
        words = tuple(audit.words[a:b])
        code = tuple(numbers[w] for w in words)
        for j in range(len(code)-3):
            for row, shapes in pre.get(code[j:j+4], ()):
                if code[j:j+len(row)] == shapes:
                    groups[shapes].add(audit.records[r][1])
                    if words[j:j+len(row)] == row:
                        typed.add(row)
    seen, counts = set(), Counter()
    for row, shapes in patterns.values():
        assert groups[shapes]
        if len(groups[shapes]) >= 3:
            counts["phrase"] += 1
        elif row in typed:
            counts["typed"] += 1
        elif shapes in seen:
            counts["duplicate"] += 1
        else:
            seen.add(shapes)
    return dict(raw=len(routes), counted=len(seen), exclusions=dict(counts))


def standalone(audit, common):
    audit.check_pairs()
    choices = {}
    for w, n in audit.support.items():
        word = audit.names[w]
        replacement = audit.idx.get(switch(word))
        if len(word) >= 3 and replacement is not None and audit.support[replacement] >= 5:
            choices[w] = replacement
    possible = {x for x, y in choices.items() if lexical(audit.names[x], audit.names[y])}
    paths = {}
    for label, first, last in audit.groups():
        score, eligible = audit.leave_out(label)
        for p in range(first, last):
            a, b = audit.rows[p][:2]
            seq = audit.words[a:b]
            members = set(seq)
            if len(members & possible) < 4:
                continue
            local = {w: choices[w] for w in members & choices.keys() if eligible(choices[w])}
            found = advance(seq, local, audit.names, score, 22_000_000)
            if found:
                paths[p] = found
    assert set(paths) <= common
    return classify(audit, paths)


def main():
    if not __debug__:
        raise SystemExit("Use Python with assertions on")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    audit = Audit(args.run)
    result = {}
    maps = load(args.run / "maps/selected.json")["selected"]
    assert len(maps) == 99
    together, largest, inside, common = {}, 0, {}, None
    for i, item in enumerate(maps, 1):
        middle, final = table(item["image"])
        raws = load(args.run / f"controls/{i:02d}/passages.json")
        kept = [q for q in raws if not q["doubt"]]
        if group(final):
            together[i] = describe(audit, kept)
            ids = {q["paragraph"] for q in raws}
            assert len(ids) == len(raws)
            together[i]["raw"] = len(ids)
            common = ids if common is None else common & ids
        else:
            largest = max(largest, len(kept))
            if group(middle):
                inside[i] = len(kept)
    assert set(together) == THREE
    assert sum(row["passages"] for row in together.values()) == 344
    assert largest == 9
    result.update(final=together, internal_only=inside, largest_other=largest,
                  raw_intersection=len(common), single_link=standalone(audit, common))
    with args.report.open("x", encoding="utf-8") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")


if __name__ == "__main__":
    main()
