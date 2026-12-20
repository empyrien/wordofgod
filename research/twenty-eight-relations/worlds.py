"""Detect a movement through the ranks including intervening terms."""

from collections import Counter, defaultdict
import re
import sys
from names import inputs, panel, names, write, dump, indicators
from directions import ALIASES

REALITIES = (
    "جماد جمادات معدن معادن معدني معدنيه جمادي",
    "نبات نباتات نباتي نباتيه",
    "حيوان حيوانات حيواني حيوانيه",
    "ملك ملكا ملائكة ملائكه ملايكة ملايكه ملايك ملائك فرشته فرشتگان",
    "جن جان اجنه اجنة جني جنيان",
    "انسان انسانية انساني انسانيه بشر اناس انسانها",
    "جامع جامعيت",
)
SKIES = (
    "بروج",
    "منازل",
    "زحل",
    "مشتري",
    "مريخ",
    "شمس خورشيد افتاب",
    "زهرة زهره ناهيد",
    "عطارد",
    "قمر ماه",
)


def dictionary(groups):
    lookup = {}
    for i, forms in enumerate(groups, 1):
        for form in forms.split():
            for link in ("", "و", "ف"):
                for prep in ("", "ب", "ل", "ك"):
                    for article in ("", "ال"):
                        prefix = link + prep + ("ل" if prep == "ل" and article else article)
                        key = prefix + form
                        assert key not in lookup or lookup[key] == str(i)
                        lookup[key] = str(i)
    return lookup


LOOK = {"beings": dictionary(REALITIES), "heavens": dictionary(SKIES), "elements": ALIASES["elements"]}
FULL = {key: "".join(sorted(set(lookup.values()))) for key, lookup in LOOK.items()}
TARGETS = {
    "beings": ("123", "1236", "123456", "123546", "1234567", "1235467"),
    "heavens": ("123456789", "3456789", "3456", "4567", "5678", "6789"),
    "elements": ("1234",),
}
PHRASES = {
    "letter_of_every_world": r"حرف (?:كل|هر) عالم",
    "written_letters": r"حروف (?:ال)?مسطر(?:ات|ه|ة)",
    "correspondence": r"(?:تطابق|مطابق[هةت]) (?:ال)?عوالم",
    "twenty_eight": r"(?:ثمان(?:ي[هة]?)? و? ?عشر(?:ين|ون)|هشت و? ?بيست|بيست و? ?هشت|٢٨|۲۸)",
}
TECH = re.compile("حرف|حروف|ابجد|هندس|مسطر")
COMPILED = {k: re.compile(v) for k, v in PHRASES.items()}


def starts(w):
    t = " ".join(w)
    for k, rx in COMPILED.items():
        for m in rx.finditer(t):
            i = t.count(" ", 0, m.start())
            if k == "twenty_eight" and not TECH.search(" ".join(w[max(i - 15, 0) : i + 16])):
                continue
            yield k, i


def identify(w, lookup):
    return [(i, lookup[t]) for i, t in enumerate(w) if t in lookup]


def bundles(z):
    for i in range(len(z) - 2):
        for j in range(i + 1, min(i + 9, len(z))):
            if z[j][0] - z[j - 1][0] > 20:
                break
            if j >= i + 2:
                yield i, j, "".join(item[1] for item in z[i : j + 1])


def score(x, kind, out, cnt):
    z = identify(x.w, LOOK[kind])
    seq = FULL[kind]
    for i, j, b in bundles(z):
        inside = (
            b in seq
            or b[::-1] in seq
            or (kind == "beings" and (b in "1235467" or b[::-1] in "1235467"))
        )
        setfit = (
            kind == "beings"
            and len(b) in {4, 6, 7}
            and "".join(sorted(b)) in {"1236", "123456", "1234567"}
        ) or (kind == "elements" and len(b) == 4 and len(set(b)) == 4)
        if (
            b not in TARGETS[kind]
            and b[::-1] not in TARGETS[kind]
            and not setfit
            and (len(b) < 4 or not inside)
        ):
            continue
        ps = [p for p, t in z[i : j + 1]]
        p, q = ps[0], ps[-1]

        def near(a, b):
            if b < 0 or b >= len(z) or abs(z[a][0] - z[b][0]) > 20:
                return ""
            return z[b][1] + ":" + x.loc(z[b][0])

        stop = min(len(x.w), q + 21)
        ibase = max(0, p - 20)
        nn = [str(k) + "@" + x.loc(ibase + r) for r, k, s in names(x.w[ibase:stop])]
        out[kind].append(
            [
                x.key,
                b,
                x.refs(ps),
                " ".join(x.w[r] for r in ps),
                near(i, i - 1),
                near(j, j + 1),
                " ".join(nn),
                *indicators(x, p),
            ]
        )
        cnt[panel(x)][kind + "_" + b] += 1


def main(args):
    out = defaultdict(list)
    cnt = defaultdict(Counter)
    for x in inputs(args):
        for k in LOOK:
            score(x, k, out, cnt)
        for key, i in starts(x.w):
            cnt[panel(x)][key] += 1
            out["cue"].append([x.key, x.loc(i), key, " ".join(x.w[i : i + 4])])
    for k in LOOK:
        write(
            k + ".csv",
            "source order positions words previous next nearby_names flags movement",
            out[k],
        )
    write("cues.csv", "source position test start", out["cue"])
    dump("worlds.json", cnt)


if __name__ == "__main__":
    main(sys.argv[1:])
