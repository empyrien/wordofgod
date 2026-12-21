"""Specificity tests for the common 1–7–4 reading of two written names."""

import json, sys, re
from collections import Counter, defaultdict
from itertools import product, permutations
from pathlib import Path
from stage import read
from positions import COMPONENTS, val, screen

SUBJECTS = {"BB": ("علي محمد", "عدم"), "BH": ("حسين علي", "حين")}
ORDER = (1, 7, 4)
EXCLUDE = {"BB00011", "BB00342"}
LETTER = re.compile(
    r"^[وف]?(?:ال)?(?:احرف|حرف|حروف|حروفات|حرفها|حروفها|حروفي|احرفي|حروفه|احرفه|حروفك|احرفك)$"
)
SEVEN = re.compile(r"^[وف]?(?:ال)?(?:سبع[هة]?|هفت|هفتگانه)$")


def sig(w1, w2):
    return bool(
        LETTER.fullmatch(w1)
        and SEVEN.fullmatch(w2)
        or SEVEN.fullmatch(w1)
        and LETTER.fullmatch(w2)
    )


def select(s, order=ORDER):
    w = s.replace(" ", "")
    return "".join(w[i - 1] for i in order)


def labels(subject):
    part, goal = SUBJECTS[subject]
    w = part.replace(" ", "")
    rest = "".join(c for i, c in enumerate(w, 1) if i not in ORDER)
    labels = defaultdict(list)
    for order in permutations(range(1, 8), 3):
        labels[select(w, order)].append("".join(map(str, order)))
    assert goal == select(w)
    assert len(w) == 7
    return labels, dict(
        input=part,
        total=val(w),
        output=goal,
        value=val(goal),
        unused=rest,
        unused_value=val(rest),
        matching_orders=labels[goal],
        distinct=len(labels),
        slot_orders={"".join(map(str, o)): select(w, o) for o in permutations(ORDER)},
    )


def namecheck(goal):
    names = set(COMPONENTS)
    rows = sorted(names | {" ".join(pair) for pair in product(names, repeat=2)})
    hits = [s for s in rows if screen(s) == goal]
    return dict(
        entries=len(rows),
        odd=sum(len(s.replace(" ", "")) % 2 for s in rows),
        seven=sum(len(s.replace(" ", "")) == 7 for s in rows),
        odd_answers=hits,
        seven_answers=[s for s in hits if len(s.replace(" ", "")) == 7],
    )


def report(cache, log=None, selector=None):
    answer = {}
    pools = {}
    ordgroups = {}
    targets = set()
    freq = defaultdict(Counter)
    counts = Counter()
    loc = []
    matching = []
    words = {1: set(), 2: set()}
    for a, (part, goal) in SUBJECTS.items():
        ordgroups[a], row = labels(a)
        targets.update(ordgroups[a])
        row["names"] = namecheck(goal)
        answer[a] = row
    answer["joint_orders"] = sorted(
        set(answer["BB"]["matching_orders"]) & set(answer["BH"]["matching_orders"])
    )
    matchforms = defaultdict(Counter)
    spans = defaultdict(Counter)
    for k, i, t in read(cache):
        w = t.split()
        idx = set()
        for j, u in enumerate(w):
            if len(u) == 7:
                words[1].add(u)
                if select(u) in ("حين", "عدم"):
                    matchforms[1][u] += 1
            if j and len(u) + len(w[j - 1]) == 7:
                pair = w[j - 1] + " " + u
                words[2].add(pair)
                if select(pair) in ("حين", "عدم"):
                    matchforms[2][pair] += 1
            if (
                j + 1 < len(w)
                and ("حرف" in u or "حروف" in u or "سبع" in u or "هفت" in u)
                and (selector(k, i, j, w) if selector else sig(u, w[j + 1]))
            ):
                lo = max(0, j - 16)
                hi = min(len(w), j + 18)
                idx.update(set(range(lo, j)) | set(range(j + 2, hi)))
                loc.append((k, i, j + 1, u, w[j + 1]))
                if log:
                    print(k, i, j + 1, " ".join(w[lo:hi]), file=log)
        # Count a location once if close to multiple signals. Bare tokens only.
        for key in [k[:2], "pooled"] + (["pooled_without_two"] if k not in EXCLUDE else []):
            counts[key] += len(w)
            counts[key + "-window"] += len(idx)
            freq[key].update(v for v in w if v in targets)
            spans[key].update(w[j] for j in idx if w[j] in targets)
        for j in sorted(idx):
            if w[j] in ("حين", "عدم"):
                matching.append((k, i, j + 1, w[j]))
    for m in [1, 2]:
        pools[m] = {"types": len(words[m])}
        for a, (_, goal) in SUBJECTS.items():
            z = {w: n for w, n in matchforms[m].items() if select(w) == goal}
            pools[m][goal] = dict(
                types=len(z),
                tokens=sum(z.values()),
                most=sorted(z, key=lambda w: (-z[w], w))[:10],
            )
    answer["seven_letter_tokens"] = pools
    answer["signal_locations"] = loc
    answer["target_locations"] = matching
    for key in ["BB", "BH", "pooled", "pooled_without_two"]:
        den = counts[key + "-window"]
        for a, (_, goal) in SUBJECTS.items():
            rows = ordgroups[a]
            amount = spans[key][goal]
            out = dict(
                tokens=counts[key],
                window_tokens=den,
                observed=amount,
                overall=freq[key][goal],
                expected_by_rate=den * freq[key][goal] / counts[key],
                better=sum(len(v) for s, v in rows.items() if spans[key][s] > amount),
                tied=sum(len(v) for s, v in rows.items() if spans[key][s] == amount),
                control_counts={s: [spans[key][s], freq[key][s]] for s in sorted(rows)},
            )
            answer[a][key] = out
    return answer


if __name__ == "__main__":
    log = open(sys.argv[3], "w", encoding="utf8") if len(sys.argv) > 3 else None
    Path(sys.argv[2]).write_text(
        json.dumps(report(sys.argv[1], log), ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
