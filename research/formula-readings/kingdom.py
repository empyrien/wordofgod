"""Compare the question and answer at Q 40:16 with the ends of other verses.
python3 -B research/formula-readings/kingdom.py RAW QURAN_JSON SIMPLE_CLEAN OUT PRIVATE
"""

import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from pathlib import Path

from moon_limits import source
from numeral_advice import alphabet, records, write

START = "لمن الملك اليوم".split()
END = "لله الواحد القهار".split()
KNOWN = {"BB00047", "BB00041"}
FOLD = str.maketrans("أإٱآى", "ااااي")
PATTERNS = [
    r"[فوبلك]?(?:ال)?ثماني[ةه]?و(?:ال)?عشر(?:ون|ين)",
    r"[فوبلك]?(?:ال)?ثمانو(?:ال)?عشر(?:ون|ين)",
    r"[وب]?بيستوهشت",
]
G = range(18, 39)
L = range(5, 26)


def key(words):
    return "".join(words).translate(FOLD)


def labels(w):
    for i, x in enumerate(w):
        if not ("ثمان" in x or "بيست" in x):
            continue
        for k in range(i + 1, min(len(w), i + 4) + 1):
            if not any(re.fullmatch(r, "".join(w[i:k])) for r in PATTERNS):
                continue
            # Accept a leading or following count noun directly or within four.
            close = [
                j
                for j in range(max(0, i - 4), min(len(w), k + 4))
                if re.fullmatch(r"[وفبلك]?(?:ال)?(?:احرف|حروف|حرف)(?:ات|ها|ا|ه|ي)?", w[j])
            ]
            yield i, k, close
            break


def chapters(j, t):
    endings = defaultdict(list)
    lengths = []
    opens = []
    for ed, data in source(j, t).items():
        six = Counter()
        allends = Counter()
        for (s, v), a in data.items():
            counts = list(accumulate(map(len, a[::-1])))
            allends.update(counts)
            if len(a) < 6:
                continue
            n = counts[5]
            six[n] += 1
            endings[key(a[-6:])].append((ed, s, v))
            if (s, v) == (40, 16):
                opens.append([ed, *map(len, a[-6:]), n])
        for n in G:
            lengths.append([ed, n, sum(six.values()), six[n], len(data), allends[n]])
    assert len(opens) == 2
    return endings, lengths, opens


def run(r, j, t, o, private):
    o.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    ends, lengths, opens = chapters(j, t)
    write(o, "kingdom-ends", "edition length at_least_six six all_verses any_suffix", lengths)
    write(o, "kingdom-words", "edition one two three four five six total", opens)
    _, v = alphabet(r)
    public = []
    raw = []
    cues = []
    ending_cases = []
    context = []
    resp = []
    responses = []
    possible = []
    measures = defaultdict(list)
    patterns = Counter()
    # Every occurrence is kept, including those with related families.
    all_known = {f for p, f, *_ in records(r, ("BB",)) if p in KNOWN}
    ss = {"", "و", "ف"}
    qs = {s + START[0] for s in ss}
    ans = {s + END[0] for s in ss}
    for p, f, lang, b, h in records(r, ("BB", "BH")):
        side = p[:2]
        w = [v[x] for x in h]
        n = len(w)
        if n < 3:
            continue

        def par(i):
            return bisect_right(b, i) + 1

        def span(a, b):
            return " ".join(w[max(a, 0) : min(b, n)])

        q = [i for i, x in enumerate(w) if x in qs and w[i + 1 : i + 3] == START[1:]]
        answers = [i for i, x in enumerate(w) if x in ans and w[i + 1 : i + 3] == END[1:]]
        for i in answers:
            leading = w[i][: -len(END[0])]
            lind = [x for x in q if i - 43 <= x <= i - 3]
            responses.append([p, f, par(i), i + 1, leading, lind[-1] + 1 if lind else 0])
            resp.append([p, par(i), i + 1, span(i - 13, i + 8)])
        for i in q:
            prefix = w[i][: -len(START[0])]
            join = "bare" if not prefix else "prefixed"
            a = i + 3
            close = [z for z in answers if a <= z and z + 3 <= a + 40]
            # The release criterion requires the literal canonical answer,
            # not its optionally prefixed form.
            direct = int(w[a : a + 3] == END)
            gap = close[0] - a if close else -1
            name = next((k for k in range(a, min(n, a + 40)) if w[k] in ans), -1)
            lens = {k: a + d for d, k in enumerate(accumulate(map(len, w[a : a + max(L)])), 1)}
            at = lens.get(15, 0)
            complete = int(15 in lens)
            countcue = [
                z
                for z, u in enumerate(w[max(0, i - 60) : i + 63], max(i - 60, 0))
                if re.search("عدد|حرف|حروف|احرف|ابجد|شماره|اعداد|احصا|بشمار|عده|عدة|حساب", u)
            ]
            sample = "known" if f in all_known else "test"
            public.append(
                [
                    p,
                    f,
                    lang,
                    par(i),
                    i + 1,
                    prefix,
                    sample,
                    direct,
                    complete,
                    at,
                    gap,
                    name + 1,
                    " ".join(str(k + 1) for k in countcue),
                ]
            )
            raw.append(
                [
                    p,
                    par(i),
                    i + 1,
                    span(a, at) if at else "",
                    span(i - 8, a + 41),
                    span(i - 60, i + 63) if countcue else "",
                ]
            )
            for name in ("all", "other", "not_direct", "without_response"):
                if name != "all" and sample == "known":
                    continue
                if name == "not_direct" and direct:
                    continue
                if name == "without_response" and gap >= 0:
                    continue
                for subset in ("bare", "combined") if join == "bare" else ("combined",):
                    measures[side, subset, name].append((p, f, set(lens)))
        # Expand candidate spelling differences solely as diagnostics.
        for i, x in enumerate(w):
            if not x.endswith("لمن") and "لمنالملك" not in x:
                continue
            u = key(w[i : i + 6])
            if i not in q and "لمنالملكاليوم" in u:
                possible.append([p, f, par(i), i + 1, span(i - 3, i + 12)])
        for i, k, near in labels(w):
            cues.append([p, f, par(i), i + 1, k, " ".join(map(str, (j + 1 for j in near)))])
            context.append([p, par(i), i + 1, span(i - 17, k + 17)])
            # Examine full six-word endings whose six words are all in the flank.
            for side2, left, right in [("before", max(0, i - 60), i), ("after", k, min(k + 60, n))]:
                for x in range(left, right - 5):
                    z = key(w[x : x + 6])
                    for ed, s, num in ends.get(z, ()):
                        gap = i - x - 6 if x < i else x - k
                        ending_cases.append(
                            [
                                p,
                                f,
                                par(i),
                                i + 1,
                                int(bool(near)),
                                side2,
                                gap,
                                x + 1,
                                x + 6,
                                len(z),
                                ed,
                                s,
                                num,
                                sha256(z.encode()).hexdigest(),
                            ]
                        )
    for k, rows in sorted(measures.items()):
        for length in L:
            test = [(p, f) for p, f, options in rows if length in options]
            patterns[k, length] = (
                len(rows),
                len(set(f for p, f, _ in rows)),
                len(test),
                len(set(f for p, f in test)),
            )
    write(
        o,
        "kingdom-lengths",
        "panel rule sample length cases families hits families_hit",
        ([*k, n, *counts] for (k, n), counts in patterns.items()),
    )
    write(
        o,
        "kingdom-questions",
        "work family lang paragraph start prefix sample immediate boundary_15 end_15 gap first_lillah numeric_tokens",
        public,
    )
    write(
        o,
        "kingdom-answers",
        "work family paragraph start prefix question_in_previous_40",
        responses,
    )
    write(o, "kingdom-numbers", "work family paragraph start end letter_words", cues)
    write(
        o,
        "kingdom-near",
        "work family paragraph number_start letter_near side gap first last length edition chapter verse sha256",
        ending_cases,
    )
    write(private, "kingdom-read", "work paragraph start to_15 context number_context", raw)
    write(private, "kingdom-number", "work paragraph start context", context)
    write(private, "kingdom-different", "work family paragraph start context", possible)
    write(private, "kingdom-elsewhere", "work paragraph start context", resp)
    print(opens, all_known)
    print(
        "Questions",
        Counter(
            (p[:2], sample, prefix, direct) for p, f, l, a, i, prefix, sample, direct, *_ in public
        ),
    )
    print("Answers", Counter((p[:2], bool(q)) for p, f, a, i, u, q in responses))
    print(
        "Numbers",
        len(cues),
        sum(bool(c[-1]) for c in cues),
        "Near",
        len(ending_cases),
        "Variant",
        len(possible),
    )
    print("15", [(k, z) for (k, n), z in patterns.items() if n == 15 and "bare" in k])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
