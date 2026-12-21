"""Make verb-template and noun-pair forecasts, without consulting the following words."""

from hashlib import sha256
import sys
from collections import defaultdict
from four_calls import KNOWN
from verbs import rows
from number_lookup import write

USED = KNOWN | {"BB00231", "BB00308", "BB00103", "BB00133", "BB00168"}
NOUN = ("الافئدة", "الارواح", "الانفس", "الاجساد")
ADJ = ("المسبحة", "المقدسة", "الموحدة", "المكبرة")
U, V, D = "وحد", "كبر", "عظم"
BASE = "سبح"
MIDDLE = ("قدس", "حمد")


def replace(a, x, y):
    return tuple(s.replace(x, y) for s in a)


def digest(rows):
    return sha256("\n".join(" ".join(s) for s in rows).encode()).hexdigest()


def pairs(w):
    for j, x in enumerate(w):
        if BASE not in x:
            continue
        for z in MIDDLE:
            q = x.replace(BASE, z)
            for stride in range(2, min(20, (len(w) - j) // 2) + 1):
                v = j + stride
                if not w[v] == q and not w[v] == "و" + q:
                    continue
                first = w[j:v]
                second = w[v : v + stride]
                if replace(first, BASE, z)[1:] != second[1:]:
                    continue
                mask = tuple(i for i, t in enumerate(first) if BASE in t)
                assert 0 in mask
                words = tuple(replace(second, z, u) for u in (U, V, D))
                yield j, stride, z, mask, w[v] != q, words


def nouns(w):
    for i in range(len(w) - 1):
        x = w[i]
        n = x[1:] if x.startswith("و") else x
        if n not in NOUN[:3]:
            continue
        j = NOUN.index(n)
        if w[i + 1] != ADJ[j]:
            continue
        words = tuple(t for k in range(j + 1, 4) for t in ("و" + NOUN[k], ADJ[k]))
        yield i, j, words


def run(paths):
    blocks = defaultdict(list)
    nom = defaultdict(list)
    for _, k, n, w in rows(*paths):
        cls = k[:2]
        if "سبح" in "".join(w):
            for j, stride, z, mask, add, words in pairs(w):
                blocks[cls].append(
                    [
                        k,
                        n,
                        j + 1,
                        stride,
                        z,
                        list(mask),
                        add,
                        digest(words),
                        words[-1][0],
                        k not in USED,
                    ]
                )
        for i, j, answers in nouns(w):
            nom[cls].append([k, n, i + 1, j + 1, answers, k not in USED])
    return dict(excluded=sorted(USED), blocks=blocks, nouns=nom)


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
