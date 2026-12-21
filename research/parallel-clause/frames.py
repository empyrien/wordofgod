"""Enumerate printed frames around 'everything' without using the covered word for selection."""

from collections import Counter
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "when-four-hundred"))
import corpus as c  # noqa: E402

DEV = {"BH05771", "BH07679", "BH07688", "BH07779", "BH08275"}
THINGS = {"شيء", "شييء", "شي", "شيي", "شيئ"}
PREP = ("علي", "في", "من", "عن", "الي")
MARK = re.compile(r"(?:و|و.{2,})$")
ASK = {"الهي", "ربي", "رب", "سبحانك", "اللهم", "اسالك", "اسئلك", "مالك", "يا", "انت"}


def inventory(base, update, census, *, expanded=False):
    for g, k, ps, language in c.corpora(base, update):
        if g == "BB" or (not expanded and k in DEV):
            continue
        census["records"] += 1
        if language.strip() != "Ara":
            continue
        census["Arabic"] += 1
        for n, w in ps.items():
            for i, word in enumerate(w):
                if i == 0 or word != "كل" or i + 2 >= len(w) or w[i + 1] not in THINGS:
                    continue
                census["thing"] += 1
                prep = w[i + 2]
                if prep in PREP and i + 3 < len(w):
                    end = i + 3
                elif len(prep) >= 3 and prep.startswith(("ب", "ل")):
                    end = i + 2
                else:
                    continue
                census["preposition"] += 1
                if not w[end].endswith(("ك", "ه")):
                    continue
                census["suffix"] += 1
                if end + 1 >= len(w) or not MARK.fullmatch(w[end + 1]):
                    continue
                census["waw"] += 1
                if (
                    i < (3 if expanded else 6)
                    or end + (7 if expanded else 10) >= len(w)
                ) and not (expanded and k in DEV):
                    continue
                census["length"] += 1
                if ASK.intersection(w[: i - 1] + w[i:]):
                    census["address"] += 1
                elif not expanded:
                    continue
                yield (g, k, n, i, end, w)


if __name__ == "__main__":
    census = Counter()
    rows = list(inventory(Path(sys.argv[1]), Path(sys.argv[2]), census))
    print(census, len(set(s[1] for s in rows)))
    print(Counter((g, w[e][-1], w[e + 1] == "و") for g, k, n, i, e, w in rows))
