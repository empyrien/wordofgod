"""Fixed Test 2 adjacency and lexicon census. Coordinates are one-based."""

from collections import Counter, defaultdict
from itertools import groupby
import json
from pathlib import Path
import sys

from tha_windows import NAMES, SEED
from positions import val
from partners import ab
from read_streams import family, groups
from verbs import rows

FIRST, SECOND = "بايات", "الحزن"
LETTERS = {c: ab[c] for c in NAMES.values()}
BASIC = set(LETTERS.values())
CONTROLS = ("all", "10", "5+5", "5+5_b_al", "5+5_exact_first_al", "exact_first", "exact_second")
SHIFT = 32
MASK = (1 << SHIFT) - 1


def counters():
    return Counter(), Counter()


class Table:
    def __init__(self):
        self.occ = counters()
        self.types = counters()
        self.families = counters()
        self.seen = set()
        self.current = (set(), set())
        self.family_count = 0
        self.basic_families = [0, 0]

    def tally(self, key, adjusted, raw):
        self.occ[0][adjusted] += 1
        self.occ[1][raw] += 1
        self.current[0].add(adjusted)
        self.current[1].add(raw)
        if key not in self.seen:
            self.seen.add(key)
            self.types[0][adjusted] += 1
            self.types[1][raw] += 1

    def flush(self):
        self.family_count += bool(self.current[0])
        for count, seen in zip(self.families, self.current):
            count.update(seen)
            seen.clear()

    def export(self):
        def one(i):
            o, t, f = self.occ[i], self.types[i], self.families[i]
            return dict(
                matches_500=[o[500], t[500], f[500]],
                matches_any_basic=[
                    sum(o[x] for x in BASIC),
                    sum(t[x] for x in BASIC),
                    self.basic_families[i],
                ],
                scores={x: [o[x], t[x], f[x]] for x in sorted(o)},
            )

        return dict(
            eligible=[sum(self.occ[0].values()), len(self.seen), self.family_count],
            adjusted=one(0),
            raw=one(1),
        )

    def close_family(self, seen):
        if seen is not None:
            for carry, current in zip(seen, self.current):
                carry.update(current)
                current.clear()
        else:
            for i, scores in enumerate(self.current):
                self.basic_families[i] += bool(scores & BASIC)
            self.flush()


def controls(a, b, la, lb):
    yield "all"
    if la + lb == 10:
        yield "10"
        if la == 5:
            yield "5+5"
            if a.startswith("ب") and b.startswith("ال"):
                yield "5+5_b_al"
                if a == FIRST:
                    yield "5+5_exact_first_al"
    if a == FIRST:
        yield "exact_first"
    if b == SECOND:
        yield "exact_second"


def local_windows(words, pin, paragraph, widths, totals, examples):
    for width in widths:
        table = totals.setdefault(width, Table())
        for i in range(len(words) - width + 1):
            phrase = words[i : i + width]
            values = [val(word) for word in phrase]
            if min(values) <= 0:
                continue
            raw = sum(values)
            adjusted = raw - sum(map(len, phrase))
            table.tally(phrase, adjusted, raw)
            if adjusted == 500 or raw == 500:
                examples.append([pin, paragraph, i + 1, list(phrase), adjusted, raw])


def run(paths):
    ids = {}
    data = []
    tables = defaultdict(lambda: {c: Table() for c in CONTROLS})
    lex = defaultdict(Table)
    repeated = defaultdict(lambda: (set(), set()))
    linked = Counter(groups().values())
    following = defaultdict(Counter)
    preceding = defaultdict(Counter)
    lex_hits = defaultdict(Counter)
    local = defaultdict(dict)
    examples = defaultdict(list)
    first_raw = val(FIRST)
    first_adj = first_raw - len(FIRST)
    for pin, record in groupby(rows(*paths), key=lambda row: row[1]):
        collection = pin[:2]
        family_key = family(pin)
        table = tables[collection]
        lexicon = lex[collection]
        for _, _, paragraph, words in record:
            encoded = []
            for word in words:
                idx = ids.get(word)
                if idx is None:
                    idx = ids[word] = len(data)
                    length, raw = len(word), val(word)
                    data.append((word, length, raw, raw - length))
                encoded.append(idx)
                word, length, raw, adjusted = data[idx]
                if raw > 0 and length == 5 and word.startswith("ال"):
                    adjusted += first_adj
                    raw += first_raw
                    lexicon.tally(idx, adjusted, raw)
                    if adjusted in BASIC or raw in BASIC:
                        lex_hits[collection][word] += 1
            for ai, bi in zip(encoded, encoded[1:]):
                a, la, va, da = data[ai]
                b, lb, vb, db = data[bi]
                if va <= 0 or vb <= 0:
                    continue
                raw, adjusted = va + vb, da + db
                key = (ai << SHIFT) | bi
                for control in controls(a, b, la, lb):
                    table[control].tally(key, adjusted, raw)
                if a == FIRST and (adjusted in BASIC or raw in BASIC):
                    following[collection][b] += 1
                if b == SECOND:
                    preceding[collection][a] += 1
            if pin == SEED:
                local_windows(words, pin, paragraph, (2,), local["work"], examples["work"])
                if paragraph == 22:
                    local_windows(
                        words, pin, paragraph, (2,), local["paragraph22"], examples["paragraph22"]
                    )
                    assert words[142:144] == (FIRST, SECOND), words[138:146]
                    local_windows(
                        words[:146],
                        pin,
                        paragraph,
                        range(1, 7),
                        local["first146"],
                        examples["first146"],
                    )
        for label, entry in [*table.items(), ("lexicon", lexicon)]:
            carry = repeated[(collection, family_key, label)] if linked[family_key] > 1 else None
            entry.close_family(carry)

    for (collection, _, label), hit in repeated.items():
        entry = lex[collection] if label == "lexicon" else tables[collection][label]
        entry.current = hit
        entry.close_family(None)
    for entries in local.values():
        for entry in entries.values():
            entry.close_family(None)

    def named(table):
        count = table.export()
        den = count["eligible"]
        return {
            letter: {
                method: count[method]["scores"].get(score, [0, 0, 0])
                for method in ("adjusted", "raw")
            }
            for letter, score in LETTERS.items()
        }, den

    def words_table(count, fixed):
        return [
            [word, n, val(word) + val(fixed) - len(word) - len(fixed), val(word) + val(fixed)]
            for word, n in sorted(count.items())
        ]

    assert len(data) <= MASK
    return dict(
        count_order=["occurrences", "distinct_ordered_types", "distinct_families"],
        score_definitions={"adjusted": "V(E)-L(E)", "raw": "V(E)"},
        basic_letter_values=LETTERS,
        controls={
            collection: {name: tab.export() for name, tab in entries.items()}
            for collection, entries in tables.items()
        },
        exact_first_following={c: words_table(following[c], FIRST) for c in tables},
        exact_second_preceding={c: words_table(preceding[c], SECOND) for c in tables},
        slot_named_adjacent={c: named(t["5+5_exact_first_al"]) for c, t in tables.items()},
        slot_named_without_fixed_first={c: named(t["5+5_b_al"]) for c, t in tables.items()},
        slot_lexicon={
            c: dict(
                named=named(t), totals=t.export(), word_matches=words_table(lex_hits[c], FIRST)
            )
            for c, t in lex.items()
        },
        local={
            scope: {width: t.export() for width, t in entries.items()}
            for scope, entries in local.items()
        },
        examples_500=examples,
    )


if __name__ == "__main__":
    result = run(sys.argv[1:4])
    Path(sys.argv[4]).write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf8",
    )
