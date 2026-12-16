"""Test letter-name indices and words explicitly located between two letters."""

from collections import Counter, defaultdict
from pathlib import Path
import json, sys
from stage import read
from positions import val
from predict import GLYPHS, LETTER_NAMES

# A separate conjunction is handled in the between pattern. Do not treat a
# solitary و as a letter name, nor count ambiguous shortened spellings as exact.
names = {s: g for g, s in zip(GLYPHS, [s for s in LETTER_NAMES if s != "زاي"])}
names["زاي"] = "ز"
WORDS = {"كلمة", "كلمه", "اسم", "لفظ"}
RANK = {"رتبة", "رتبه", "مقام", "حرف"}


def bare(s):
    return s[2:] if s.startswith("ال") and len(s) > 2 else s


def letter(s):
    return names.get(s) or names.get(bare(s))


def prior(w, j):
    return next(
        ((r, letter(w[r])) for r in range(j - 1, max(j - 9, -1), -1) if letter(w[r])),
        (None, None),
    )


def where(w, j):
    return " ".join(w[max(0, j - 10) : j + 12])


def scan(cache, proof=None):
    by = defaultdict(
        lambda: dict(totals=Counter(), direct=[], broader=[], between=[], other_jim=[])
    )
    for k, i, t in read(cache):
        a = by[k[:2]]
        c = a["totals"]
        w = t.split()

        def note(key, j, row):
            a[key].append([k, i, j + 1, *row])
            if proof:
                print(key, k, i, j + 1, where(w, j), file=proof)

        for j, u in enumerate(w):
            if "ثمر" in u:
                word = bare(u)
                c["unprefixed_article_optional_exact"] += word == "ثمر"
                if word.startswith("ثمر"):
                    c["word_begins_with_three"] += 1
                c["contiguous_three"] += 1
            if j and w[j - 1] == "في" and u == "الجيم":
                note("other_jim", j, [])
            if u == "من" and j > 0 and j + 2 < len(w) and bare(w[j + 1]) in WORDS:
                target = w[j + 2]
                for m in range(j - 1, max(j - 6, -1), -1):
                    index = letter(w[m])
                    if not index:
                        continue
                    n = val(index)
                    pivot = m - 1
                    if pivot >= 0 and bare(w[pivot]) in RANK:
                        pivot -= 1
                    r, answer = prior(w, max(0, pivot))
                    # Exact comparison uses the anchor immediately before
                    # the index. A non-preposition can itself be a letter.
                    if pivot >= 0 and letter(w[pivot]):
                        r, answer = pivot, letter(w[pivot])
                    rule = "direct" if (m == j - 1 and m > 0 and w[m - 1] == "في") else "broader"

                    def check(s):
                        if n > len(s):
                            return "out"
                        if answer is None:
                            return "unscored"
                        return "match" if s[n - 1] == answer else "miss"

                    note(rule, m, [index, n, answer, target, check(bare(target)), check(target)])
            if u not in ("بين", "ميان") or j + 2 >= len(w):
                continue
            b = j + 1
            if w[b] in ("حرف", "حرفي", "حرفين", "حرفان", "دو"):
                b += 1
            if b + 1 >= len(w) or not letter(w[b]):
                continue
            tail = b + 1
            if w[tail] == "و":
                tail += 1
            if tail >= len(w):
                continue
            rhs = w[tail]
            if rhs.startswith("و") and not letter(rhs):
                rhs = rhs[1:]
            g2 = letter(rhs)
            if not g2:
                continue
            r, g = prior(w, j)
            g1 = letter(w[b])
            trial = g1 + g + g2 if g else ""
            targets = []
            for s in range(tail + 1, min(len(w) - 1, tail + 13)):
                if bare(w[s]) in WORDS - {"لفظ"}:
                    targets.append(w[s + 1])
            matches = [(x, trial in bare(x)) for x in targets] if trial else []
            note("between", j, [g1, g, g2, targets, matches])
    return dict(by)


if __name__ == "__main__":
    proof = open(sys.argv[4], "w", encoding="utf8") if len(sys.argv) > 4 else None
    result = {**scan(sys.argv[1], proof), **scan(sys.argv[2], proof)}
    Path(sys.argv[3]).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    for k, a in result.items():
        print(k, {s: len(v) for s, v in a.items()}, a["totals"])
