"""Lexical filter for the seven associated metal names in both orders."""

from collections import Counter, defaultdict
import sys
from names import inputs, panel, write, dump

GROUPS = (
    "رصاص سرب اسرب ابار سربا",
    "قصدير قلعي قلع ارزير ارزيز",
    "حديد اهن فولاذ پولاد",
    "ذهب ذهبا طلا زر ذهبي",
    "نحاس نحاسا مس",
    "زيبق زيبقي جيوه زئبق سيماب",
    "فضة فضه نقره سيم ورق",
)
LOOK = {
    p + a + f: str(n)
    for n, g in enumerate(GROUPS, 1)
    for f in g.split()
    for p in ("", "و", "ف", "ب", "وب", "فب", "ك", "وك")
    for a in ("", "ال")
}
WHITE = {"ابيض", "الابيض", "سفيد", "بيضاء", "البيضاء"}


def mentions(w):
    for i, t in enumerate(w):
        if t in LOOK:
            rank = LOOK[t]
            if rank == "1" and i + 1 < len(w) and w[i + 1] in WHITE:
                rank = "2"
            yield i, rank


def main(args):
    out = []
    totals = defaultdict(Counter)
    for x in inputs(args):
        cnt = totals[panel(x)]
        occ = list(mentions(x.w))
        cnt["tokens"] += len(occ)
        for i in range(len(occ)):
            for n in range(4, 8):
                z = occ[i : i + n]
                if len(z) < n or len(set(t for p, t in z)) < n:
                    break
                high = max(b[0] - a[0] for a, b in zip(z, z[1:]))
                if high > 20 and (n < 6 or z[-1][0] - z[0][0] >= 250):
                    continue
                label = "".join(t for p, t in z)
                order = (
                    "descending"
                    if label in "1234567"
                    else "ascending"
                    if label[::-1] in "1234567"
                    else "other"
                )
                cnt[str(n) + "_" + order] += 1
                ps = [p for p, t in z]
                out.append(
                    [
                        x.key,
                        n,
                        label,
                        high,
                        z[-1][0] - z[0][0] + 1,
                        order,
                        x.refs(ps),
                        " ".join(x.w[p] for p in ps),
                    ]
                )
    write("metals.csv", "source size ranks max_gap span orientation positions words", out)
    dump("metals.json", totals)


if __name__ == "__main__":
    main(sys.argv[1:])
