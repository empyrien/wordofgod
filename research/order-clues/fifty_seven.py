"""Score the frozen BB00299 calls and document exploratory corpus parallels."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby, zip_longest
import json
from pathlib import Path

from circle_text import quran
from nine_frame import books
from verb_context import MONTHS
from verbs import rows

CALENDAR = "BB00299"
OTHER = "BB00004"
TIME = "في كل حين وقبل حين وبعد حين".split()
INVOCATION = ["سبحانك", "اللهم"]
PRONOUNS = (["انك", "انت"], ["انت", "انت"])
ACTION_FORMS = """
عبد عابد; سجد ساجد; قنت قانت; خضع خاضع; خشع خاشع; ذكر ذاكر; شكر شاكر;
سبح مسبح سابح; قدس مقدس; وحد موحد; كبر مكبر; رجو راج راجي; عين استعين مستعين
"""
NAME_VARIANTS = {"السلطنة": "سلطان"}
MAX_GAP = 24


def name_key(word):
    if word in NAME_VARIANTS:
        return NAME_VARIANTS[word]
    if word.startswith("ال"):
        return word[2:]
    return word


def action_forms():
    keys = {}
    for group in ACTION_FORMS.replace("\n", " ").split(";"):
        root, *stems = group.split()
        for stem in (root, *stems):
            keys[stem] = root
            keys["ن" + stem] = root
            for ending in ("ين", "ون"):
                keys[stem + ending] = root
                keys["ال" + stem + ending] = root
    keys["نستعين"] = "عين"
    return keys


def run_lengths(flags):
    return [list(group) for passed, group in groupby(flags, key=lambda x: x[1]) if passed]


def forecast(p, calendar_key):
    months = []
    for n, month in enumerate(MONTHS, 2):
        w = p[n]
        expected = "ال" + month
        exact_name = w[:2] == ["ولله", expected]
        stem_name = w[0] == "ولله" and name_key(w[1]) == month
        time_at = [i + 1 for i in range(len(w) - len(TIME) + 1) if w[i : i + len(TIME)] == TIME]
        months.append(
            dict(
                paragraph=n,
                expected=expected,
                opening=w[:2],
                exact_name=exact_name,
                stem_name=stem_name,
                time_positions=time_at,
                time_at_close=w[-len(TIME) :] == TIME,
            )
        )
    hits = defaultdict(list)
    frames = defaultdict(list)
    for n, w in p.items():
        for i, token in enumerate(w):
            key = calendar_key(token)
            if key in MONTHS:
                hits[key].append([n, i + 1, token])
            if token == "ولله" and i + 1 < len(w):
                frames["ولله"].append([n, i + 1, w[i + 1]])
            if w[i : i + 2] == INVOCATION and i + 4 < len(w):
                frames["سبحانك اللهم"].append([n, i + 1, w[i + 2 : i + 5]])
    alternation = []
    for n in range(21, 61):
        w = p[n]
        form = PRONOUNS[n % 2]
        alternation.append(
            dict(
                paragraph=n,
                expected_pronouns=form,
                opening=w[:5],
                word_count=len(w),
                pronouns=w[2:4] == form,
                frame=w[:5] == [*INVOCATION, *form, "خير"],
                full=w[:5] == [*INVOCATION, *form, "خير"]
                and len(w) == 6
                and w[-1].endswith("ين"),
            )
        )
    out = {}
    for key, flags in [
        (
            "month_exact",
            [(x["paragraph"], x["exact_name"]) for x in months[1:]],
        ),
        (
            "month_stem",
            [(x["paragraph"], x["stem_name"]) for x in months[1:]],
        ),
        (
            "month_exact_with_close",
            [(x["paragraph"], x["exact_name"] and x["time_at_close"]) for x in months[1:]],
        ),
        (
            "month_stem_with_close",
            [(x["paragraph"], x["stem_name"] and x["time_at_close"]) for x in months[1:]],
        ),
        ("alternation_pronouns", [(x["paragraph"], x["pronouns"]) for x in alternation]),
        ("alternation_frame", [(x["paragraph"], x["frame"]) for x in alternation]),
        ("alternation_full", [(x["paragraph"], x["full"]) for x in alternation]),
    ]:
        runs = [[r[0][0], r[-1][0]] for r in run_lengths(flags)]
        out[key] = dict(
            correct=sum(passed for _, passed in flags),
            longest=max((b - a + 1 for a, b in runs), default=0),
            runs=runs,
        )
    return dict(
        calendar=months,
        name_occurrences={month: hits[month] for month in MONTHS},
        different_stems_in_text=sum(bool(v) for v in hits.values()),
        correct_on_unseen_alternation_calls=sum(
            r["full"] for r in alternation if 21 <= r["paragraph"] <= 54
        ),
        alternation=alternation,
        formula_occurrences=dict(frames),
        scores=out,
    )


def describe(p):
    sections = {}
    bounds = {
        "first19": (2, 20),
        "second19": (21, 39),
        "third19": (40, 58),
        "additional_divine_attributes": (21, 28),
        "titles": (29, 42),
        "superlatives": (43, 54),
        "khayr": (55, 58),
        "khayr_closure": (60, 60),
    }
    for name, (a, b) in bounds.items():
        blocks = []
        for n in range(a, b + 1):
            w = p[n]
            index = 1 if w[0] == "ولله" else 4 if w[2:4] in PRONOUNS else None
            term = w[index] if index is not None else None
            if term == "خير":
                index += 1
            blocks.append(
                [
                    n,
                    w[:index] if index is not None else w[:2],
                    w[index] if index is not None else None,
                    w[-1],
                ]
            )
        sections[name] = blocks
    return sections


def superlative_links(p):
    observed = []
    for n in range(43, 59):
        w = p[n]
        comparative, agent = w[-2:]
        bare_agent = name_key(agent).removesuffix("ين")
        comparative_base = comparative.removeprefix("ا")
        agent_base = (
            bare_agent[0] + bare_agent[2:]
            if len(bare_agent) == 4 and bare_agent[1] == "ا"
            else bare_agent
        )
        observed.append(
            dict(
                paragraph=n,
                opening=w[:4],
                pair=[comparative, agent],
                bases=[comparative_base, agent_base],
                identical_stem=comparative == bare_agent,
                productive_match=comparative.startswith("ا") and comparative_base == agent_base,
            )
        )
    return observed


def align(reference, observed, key):
    a = [key(x) for x in reference]
    b = [key(x) for x in observed]
    positional = [i for i, (x, y) in enumerate(zip_longest(a, b), 1) if x is not None and x == y]
    shared = [
        [i, j] for i, x in enumerate(a, 1) for j, y in enumerate(b, 1) if x is not None and x == y
    ]
    paths = {}
    for i, j in shared:
        previous = max(
            (path for (ii, jj), path in paths.items() if ii < i and jj < j),
            key=len,
            default=[],
        )
        paths[i, j] = [*previous, [i, j]]
    return dict(
        positional=positional,
        shared_positions=shared,
        longest_in_order_subsequence=max(paths.values(), key=len, default=[]),
    )


def compare(refs, sections, keys):
    out = {}
    for name, blocks in sections.items():
        targets = {"first_term": [r[2] for r in blocks], "last_term": [r[3] for r in blocks]}
        out[name] = {
            ref: {
                selection: {
                    "exact": align(reference, words, lambda x: x),
                    "letter_changes": align(reference, words, keys[ref]),
                }
                for selection, words in targets.items()
            }
            for ref, reference in refs.items()
        }
    return out


def sequence_spans(words, observed, at, index):
    """Retain every maximal unit-step run in the projection onto a reference vocabulary."""
    matches = [(j, index[w]) for j, w in enumerate(observed) if w in index]
    result = []
    run = []
    for j, rank in matches:
        if run and (rank != run[-1][1] + 1 or j - run[-1][0] > MAX_GAP):
            if len(run) >= 3:
                result.append([[at(i), words[i], r + 1] for i, r in run])
            run = []
        run.append((j, rank))
    if len(run) >= 3:
        result.append([[at(i), words[i], r + 1] for i, r in run])
    return result


def scan(stream, endings, refs, keys):
    ending_hits = defaultdict(lambda: defaultdict(list))
    spans = defaultdict(lambda: defaultdict(list))
    all_khayr = defaultdict(Counter)
    totals = defaultdict(Counter)
    indices = {}
    for tag, ref in refs.items():
        indices[(tag, "exact")] = {word: i for i, word in enumerate(ref)}
        indices[(tag, "letter_changes")] = {keys[tag](word): i for i, word in enumerate(ref)}
    for origin, work, words, at in stream:
        totals[origin].update(works=1, words=len(words))
        for j in range(len(words) - 1):
            if words[j] != "خير":
                continue
            totals[origin]["all_exact_khayr_tokens_with_next_word"] += 1
            ending = words[j + 1]
            all_khayr[origin][ending] += 1
            if ending in endings:
                a, b = at(j), at(j + 1)
                scope = "same_unit" if a[0] == b[0] else "cross_unit"
                terminal = j + 2 == len(words) or at(j + 2)[0] != b[0]
                ending_hits[ending][origin].append([work, a, b, scope, terminal])
        action_normalized = [keys["actions_408"](w) for w in words]
        name_normalized = [keys["months"](w) for w in words]
        for (tag, mode), index in indices.items():
            observed = words
            if mode != "exact":
                observed = name_normalized if tag == "months" else action_normalized
            spans[tag][mode].extend(
                [origin, work, result] for result in sequence_spans(words, observed, at, index)
            )
    return dict(
        totals=totals,
        endings={
            term: {
                "hits": ending_hits[term],
                "counts": {
                    c: {
                        "same_unit": sum(h[3] == "same_unit" for h in ending_hits[term][c]),
                        "same_unit_at_end": sum(
                            h[3] == "same_unit" and h[4] for h in ending_hits[term][c]
                        ),
                        "cross_unit": sum(h[3] == "cross_unit" for h in ending_hits[term][c]),
                    }
                    for c in totals
                },
            }
            for term in endings
        },
        sequence_spans=spans,
        all_khayr_followers=all_khayr,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("simple", "inventory", "abdulbaha", "prayers", "output"):
        parser.add_argument(name, type=Path)
    a = parser.parse_args()
    paths = (a.inventory, a.abdulbaha, a.prayers)
    selected = {}
    other = None
    for _, k, n, w in rows(*paths):
        if k == CALENDAR:
            selected[n] = list(w)
        elif k == OTHER and n == 408:
            other = list(w)
        if other and len(selected) == 60:
            break
    assert sorted(selected) == list(range(1, 61)) and len(other) == 88
    assert len(selected[59]) == 24
    refs = dict(
        months=["ال" + w for w in MONTHS],
        actions_408=other[7::8],
        actions_59=selected[59][3::2],
    )
    assert all(len(refs[x]) == 11 for x in ("actions_408", "actions_59"))
    action = action_forms()

    def action_key(word):
        if not word:
            return None
        return action.get(word) or (action.get(word[1:]) if word.startswith("و") else None)

    def calendar_key(word):
        if word is None:
            return None
        bare = word[1:] if word.startswith("وال") else word
        return name_key(bare)

    keys = {"months": calendar_key, "actions_408": action_key, "actions_59": action_key}
    assert all(all(keys[tag](word) for word in ref) for tag, ref in refs.items())
    sections = describe(selected)
    endings = {selected[n][-1] for n in (55, 56, 57, 58, 60)}
    verses = quran(a.simple, "simple")

    def stream():
        for book, words, at in books(paths):
            yield book[:2], book, words, at
        for sura, items in groupby(verses.items(), key=lambda row: row[0].split(".")[0]):
            words = []
            coordinates = []
            for verse, tokens in items:
                words.extend(tokens)
                coordinates.extend((verse, i) for i in range(1, len(tokens) + 1))
            yield "Q", sura, words, coordinates.__getitem__

    digest = {
        x.name: sha256(x.read_bytes()).hexdigest()
        for x in (
            a.simple,
            a.inventory,
            a.abdulbaha,
            Path(__file__).with_name("prayer-sources.json"),
        )
    }
    related = scan(stream(), sorted(endings), refs, keys)
    output = dict(
        input_sha256=digest,
        sources={
            f"{CALENDAR}:{n}": sha256(" ".join(w).encode()).hexdigest()
            for n, w in selected.items()
        },
        other_source_sha256=sha256(" ".join(other).encode()).hexdigest(),
        references=refs,
        letter_changes=dict(month_variant=NAME_VARIANTS, action_lookup=action, max_gap=MAX_GAP),
        forecast=forecast(selected, calendar_key),
        superlative_links=superlative_links(selected),
        action_list_comparison={
            "exact": align(refs["actions_408"], refs["actions_59"], lambda x: x),
            "letter_changes": align(refs["actions_408"], refs["actions_59"], action_key),
        },
        sections=sections,
        comparisons=compare(refs, sections, keys),
        round_to_round={
            later: {
                mode: align(
                    [r[2] for r in sections["first19"]],
                    [r[2] for r in sections[later]],
                    transform,
                )
                for mode, transform in [("exact", lambda x: x), ("letter_changes", calendar_key)]
            }
            for later in ("second19", "third19")
        },
        corpus=related,
    )
    a.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
