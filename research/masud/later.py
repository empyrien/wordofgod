"""Find named openings, all matching pairs and the forms with medial waw."""

from collections import Counter, defaultdict, deque
from itertools import chain, pairwise, permutations
from pathlib import Path
import sys

from openings import HERE, TARGET, SUFFIX, c, total, value
from ends import earlier, later


LONG = ("موجود", "مفقود", "مقصود")
SHORT = tuple(w[:-2] + w[-1] for w in LONG)
SETS = {"short": SHORT, "long": LONG}
FORMS = {
    p + w: (group, w)
    for group, words in SETS.items()
    for w in words
    for p in ("", "و", "ال", "وال")
}
CUES = {p + w: w for w in TARGET for p in ("", "و", "ب")}
POSSIBLE = {t[:j] for t in CUES for j in range(1, len(t) + 1)}
LOOKUP = {"كه": 278, "هك": 278, "حم": 195, "مح": 195}
GROUPS = ("SA", "SK", "BB", "BH", "AB")


def tokens(rows):
    for p, s in rows:
        words = s.replace("ۥ", "").replace("ۦ", "").split()
        for j, w in enumerate(words, 1):
            yield p, j, w


def openings(words):
    # One cue per starting token. If a preceding free-standing و or ب
    # is separated by a space, do not count the sequence twice.
    for i, (p, _, word) in enumerate(words):
        if word in ("و", "ب") or word not in POSSIBLE:
            continue
        s = word
        j = i
        while s in POSSIBLE:
            if s in CUES:
                yield i, j, CUES[s]
                break
            j += 1
            if j >= len(words) or words[j][0] != p:
                break
            s += words[j][2]


def find_cues(k, words):
    for i, j, title in openings(words):
        expected = TARGET[title]
        p, w, _ = words[i]
        seq = words[j + 1 : j + 20]
        row = dict(
            pin=k,
            p=p,
            word=w,
            surface=" ".join(t[2] for t in words[i : j + 1]),
            opening=title,
            target=expected,
            number=value(expected),
            following=len(seq),
            first_five=" ".join(t[2] for t in seq[:5]),
        )
        for window in (5, 19):
            choices = []
            for left, right in pairwise(seq[:window]):
                if left[0] != right[0]:
                    continue
                a, b = left[2], right[2]
                number = total(a, b)
                if number is None:
                    continue
                choices.append(
                    (
                        left[0],
                        left[1],
                        a + " " + b,
                        a[-1] + b[-1] == title[:2],
                        number == row["number"],
                    )
                )
            row["pairs" + str(window)] = len(choices)
            row["suffix" + str(window)] = " | ".join(r[2] for r in choices if r[3])
            row["sum" + str(window)] = " | ".join(r[2] for r in choices if r[4])
            row["both" + str(window)] = " | ".join(
                f"{m}.{n} {pair}" for m, n, pair, h, t in choices if h and t
            )
        yield row


def near(k, words, unigrams):
    # Position is one-based across nonempty words in a work.
    recent = {"short": deque(), "long": deque()}
    for i, (p, j, t) in enumerate(words, 1):
        if t not in FORMS:
            continue
        group, w = FORMS[t]
        unigrams[k[:2], group, w] += 1
        q = recent[group]
        while q and i - q[0][0] >= 19:
            q.popleft()
        for a, (start, source, at, word) in enumerate(q):
            if w == word:
                continue
            yield dict(
                pin=k,
                form=group,
                terms=2,
                order=word + " " + w,
                p=source,
                word=at,
                end_p=p,
                end_word=j,
                positions=f"{start} {i}",
                span=i - start + 1,
            )
            for b, (mid, _, _, term) in enumerate(q):
                if b > a and term not in (word, w):
                    yield dict(
                        pin=k,
                        form=group,
                        terms=3,
                        order=" ".join((word, term, w)),
                        p=source,
                        word=at,
                        end_p=p,
                        end_word=j,
                        positions=f"{start} {mid} {i}",
                        span=i - start + 1,
                    )
        q.append((i, p, j, w))


def inventory(base, folder):
    for k, pars in chain(earlier(folder), later(base)):
        yield k, list(tokens(pars))


def main(base, folder, out):
    cue_rows = []
    proximity = []
    readings = []
    counts = defaultdict(Counter)
    unigrams = Counter()
    errors = Counter()
    common = set(SUFFIX)
    for k, words in inventory(base, folder):
        section = k[:2]
        m = counts[section]
        m["texts"] += 1
        m["nonempty"] += bool(words)
        m["words"] += len(words)
        cue_rows.extend(find_cues(k, words))
        proximity.extend(near(k, words, unigrams))
        for (p, j, a), (r, _, b) in pairwise(words):
            if p != r or len(a) < 2 or len(b) < 2:
                continue
            m["pairs"] += 1
            n = total(a, b)
            if n is None:
                errors[section] += 1
                continue
            m["eligible"] += 1
            if n == 278:
                m["total278"] += 1
            if n == 195:
                m["total195"] += 1
            s = a[-1] + b[-1]
            if s not in common:
                continue
            m[s] += 1
            if n != LOOKUP[s]:
                continue
            m[s + "_hit"] += 1
            m["exact"] += a == "ربك" and b == "عبده"
            readings.append(
                dict(pin=k, p=p, word=j, pair=a + " " + b, ends=s, number=n)
            )
    fields = (
        "texts",
        "nonempty",
        "words",
        "pairs",
        "eligible",
        "total278",
        "total195",
        *SUFFIX,
        *(s + "_hit" for s in SUFFIX),
        "exact",
    )
    stats = [
        dict(
            section=sec,
            unscored=errors[sec],
            **{key: counts[sec][key] for key in fields},
        )
        for sec in GROUPS
    ]
    combo = Counter((r["pin"][:2], r["form"], r["order"]) for r in proximity)
    summary = []
    for sec in GROUPS:
        for group, items in SETS.items():
            for n in range(1, 4):
                for perm in permutations(items, n):
                    t = " ".join(perm)
                    count = unigrams[sec, group, t] if n == 1 else combo[sec, group, t]
                    summary.append(
                        dict(section=sec, form=group, terms=n, order=t, count=count)
                    )
    opportunities = []
    for sec in GROUPS:
        for title in TARGET:
            d = [
                r
                for r in cue_rows
                if r["pin"].startswith(sec) and r["opening"] == title
            ]
            row = dict(
                section=sec,
                opening=title,
                cues=len(d),
                texts=len({r["pin"] for r in d}),
            )
            for n in ("5", "19"):
                row["with_pairs" + n] = sum(bool(r["pairs" + n]) for r in d)
                row["pairs" + n] = sum(r["pairs" + n] for r in d)
                for col in ("suffix", "sum", "both"):
                    row[col + n] = sum(bool(r[col + n]) for r in d)
            opportunities.append(row)
    out.mkdir(parents=True, exist_ok=True)
    for filename, data in (
        ("cues", cue_rows),
        ("transfer", opportunities),
        ("all-pairs", readings),
        ("background", stats),
        ("related", proximity),
        ("waw-counts", summary),
    ):
        c.write(out / (filename + ".csv"), data)
    for r in stats:
        print(r)
    print("Cues", len(cue_rows), "full sets", sum(r["terms"] == 3 for r in proximity))
    return cue_rows, readings, proximity, summary, stats


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), HERE)
