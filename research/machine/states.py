"""Executable reconstruction and one proposed composition. See plan.md."""

from pathlib import Path
import sys
import re
import json
import random
from hashlib import sha256
from collections import Counter
from itertools import combinations
from bisect import bisect_right

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "order-clues"
sys.path.insert(0, str(PRIOR))
from refrain import alpha, ab, val, family, read, HASHES  # noqa: E402
from bridge import records as records  # noqa: E402

LETTERS = "المصركهيعطسحقن"
KEY = tuple(
    "".join(c for c in alpha if c in LETTERS and int(str(ab[c])[0]) == d)
    for d in range(1, 10)
)
assert KEY == ("ايق", "كر", "ل", "م", "هن", "س", "ع", "ح", "طص")
ORD = (3, 1, 4, 2, 7, 5, 9, 6, 8)
ROLES = ("key", "scramble", "alternative", "intact")


def write(out, x):
    Path(out).write_text(
        json.dumps(x, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )


def digest(s):
    return sha256(s.encode()).hexdigest()


def key(k):
    return digest("machine17/" + k)


def fold(k):
    return int(key(k), 16) % 2


def numbers():
    # Standard sequence of initials in 29 surahs. Include repeats.
    initials = "الم الم المص الر الر الر المر الر الر كهيعص طه طسم طس طسم الم الم الم الم يس ص حم حم حمعسق حم حم حم حم ق ن".split()
    assert len(initials) == 29 and initials[22] == "حمعسق"
    raw = "".join(initials)
    seen = ""
    trace = []
    for i, t in enumerate(initials, 1):
        new = "".join(c for c in dict.fromkeys(t) if c not in seen)
        seen += new
        if new:
            trace.append([i, t, new, val(seen)])
    assert seen == LETTERS and val(seen) == val("المتكبر") == 693
    bases = [28, 58]
    rows = []
    for i, row in enumerate(KEY, 1):
        terms = [
            i * int(format(m, "b"))
            for m in range(1, 16)
            if i * int(format(m, "b")) <= val("المستغيث")
        ]
        bases.append(sum(sum(map(int, str(x))) for x in terms))
        assert val(row) in terms
        rows.append([i, row, val(row), terms.index(val(row)) + 1])
    assert sum(bases) == val("متكبر") == 662
    # Enumerate by splitting the alphabet in two. Each subset has one decomposition.
    right = {}
    for size in range(15):
        for t in combinations(alpha[14:], size):
            right.setdefault((size, sum(ab[c] for c in t)), []).append("".join(t))
    sets = []
    for size in range(15):
        for t in combinations(alpha[:14], size):
            for u in right.get((14 - size, 693 - sum(ab[c] for c in t)), []):
                sets.append("".join(t) + u)
    assert len(sets) == len(set(sets)) == 269

    def profile(s):
        return Counter(str(ab[c])[0] for c in s)

    return dict(
        openings=initials,
        raw=raw,
        raw_value=val(raw),
        raw_length=len(raw),
        first_seen=trace,
        unique=seen,
        rows=rows,
        base=bases,
        subsets=len(sets),
        digits_covered=Counter(len(profile(s)) for s in sets),
        columns=[next(c for c in alpha if ab[c] == 10**i) for i in range(4)],
    )


def cues(path):
    out = []
    for k, n, s in read(path):
        if not k.startswith("BH") or k != family(k):
            continue
        w = s.split()
        for p in ("", "[وفبل]?"):
            state = []
            for j, t in enumerate(w):
                if re.fullmatch(
                    p + ("الالف", "العشرات", "ال(?:مات|مئات|ميات)")[len(state)], t
                ):
                    state.append(j + 1)
                    if len(state) == 3:
                        break
            if len(state) == 3:
                out.append([k, n, int(bool(p)), state])
                break
    return out


def panel():
    rng = random.Random(69317)
    out = [KEY]
    while len(out) < 200:
        a = list(KEY)
        rng.shuffle(a)
        if tuple(a) not in out:
            out.append(tuple(a))
    while len(out) < 399:
        a = list(LETTERS)
        rng.shuffle(a)
        r = []
        i = 0
        for g in KEY:
            r.append("".join(sorted(a[i : i + len(g)], key=ab.get)))
            i += len(g)
        if tuple(r) not in out:
            out.append(tuple(r))
    return out


def follow(words, rows=KEY, any_hit=False):
    # Reference machine, also works on the shuffled groupings.
    goal = 0
    seen = set()
    running = 0
    emitted = []
    for j, w in enumerate(words, 1):
        current = rows[goal]
        for c in w:
            if c in current and c not in seen:
                seen.add(c)
                running += ab[c]
                if running == val(current) or any_hit:
                    emitted.append(j)
                    goal = (goal + 1) % len(rows)
                    seen.clear()
                    running = 0
                    break
        if len(emitted) == 2 * len(rows):
            break
    return emitted


def index(w):
    out = {c: [] for c in LETTERS}
    for i, t in enumerate(w, 1):
        for c in set(t) & out.keys():
            out[c].append(i)
    return out


def land(ix, rows):
    # The finishing position is the latest of the first arrivals.
    p = 0
    positions = []
    for group in rows * 2:
        latest = p
        for c in group:
            loc = ix[c]
            i = bisect_right(loc, p)
            if i == len(loc):
                return positions
            if loc[i] > latest:
                latest = loc[i]
        positions.append(latest)
        p = latest
    return positions


def versions(loc, alt):
    return dict(
        zip(
            ROLES,
            (
                loc,
                [loc[b + i - 1] for b in (0, 9) for i in ORD],
                alt,
                list(range(loc[0], loc[0] + 18)),
            ),
        )
    )


def words(w, positions):
    return " ".join(w[j - 1] for j in positions)


if __name__ == "__main__":
    assert sha256(Path(sys.argv[1]).read_bytes()).hexdigest() == HASHES[0]
    out = dict(grammar=numbers(), hits=cues(sys.argv[1]))
    print(out)
    write(sys.argv[2], out)
