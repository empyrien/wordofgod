"""Parallel orders of the stages of writing, with an explicit surface-form ledger."""

from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "land-and-lord"))
from turns import corpus, save, ARTICLES, PREFIXES  # noqa: E402


def forms(*terms):
    return frozenset(p + t for p, t in product(PREFIXES + ARTICLES, terms))


CATEGORIES = {
    "point": forms("نقطة", "نقطه"),
    "alif": forms("الف"),
    "spread": forms(
        "مبسوطة",
        "مبسوطه",
        "منبسطة",
        "منبسطه",
        "مبسوط",
        "منبسط",
        "گسترده",
        "گشوده",
        "ممدودة",
        "ممدوده",
    ),
    "ba": forms("باء"),
    "letters": forms("حروف", "احرف", "حروفات", "حرفها", "حرفهاي", "حروفها"),
    "word": forms("كلمة", "كلمه", "لفظ", "واژه"),
    "words": forms(
        "كلمات", "الفاظ", "كلمهها", "كلمههاي", "واژگان", "واژهها", "واژههاي", "سخنان"
    ),
    "combined": forms(
        "مركبة", "مركبه", "مركبات", "مركب", "تركيبي", "منضمة", "منضمه", "پيوسته"
    ),
    "effect": forms("اثر", "اثار", "تاثير", "تاثيرات", "نتيجه", "اثربخشي"),
    "gen": forms("جنة", "جنه", "جنان", "جنات", "بهشت"),
    "chain": forms("سلسلة", "سلسله", "سلاسل", "زنجير", "زنجيره"),
    "seventh": forms("سابع", "سابعة", "سابعه", "هفتم", "هفتمين", "7"),
    "eighth": forms("ثامن", "ثامنة", "ثامنه", "هشتم", "هشتمين", "8"),
    "eight": forms(
        "ثمان", "ثمانية", "ثمانيه", "ثمانيا", "ثماني", "ثمنية", "ثمنيه", "هشت", "8"
    ),
    "rivers": forms("انهار", "رودها", "نهرها", "نهرهاي", "رودهاي"),
    "reflections": forms("عكوس", "عكس", "عكوسات", "معكوس", "معكوسة", "معكوسه"),
}
STAGES = ("مشية", "ارادة", "قدر", "قضاء", "اذن", "اجل", "كتاب")
for i, name in enumerate(STAGES):
    CATEGORIES[str(i + 1)] = forms(name, name.replace("ة", "ه"))
INDEX = defaultdict(set)
for key, variants in CATEGORIES.items():
    for v in variants:
        INDEX[v].add(key)
LANG = ("point", "alif", "third", "letters", "word", "phrase", "result")


def classify(words):
    raw = defaultdict(list)
    for i, w in enumerate(words):
        for key in INDEX.get(w, ()):
            raw[key].append((i, i))
    for a, b, tag in [
        ("alif", "spread", "horizontal"),
        ("words", "combined", "phrase"),
        ("effect", "words", "result"),
        ("reflections", "rivers", "mirror"),
        ("chain", "eight", "eight_chain"),
        ("gen", "seventh", "seventh_gen"),
        ("gen", "eighth", "eighth_gen"),
    ]:
        for i, _ in raw[a]:
            if i + 1 < len(words) and words[i + 1] in CATEGORIES[b]:
                raw[tag].append((i, i + 1))
    raw["third"] = sorted(raw["horizontal"] + raw["ba"])
    for i, _ in raw["eight"]:
        if (
            i + 1 < len(words)
            and words[i].endswith("هشت")
            and words[i + 1] in CATEGORIES["chain"]
        ):
            raw["eight_chain"].append((i, i + 1))
    for key, spelling in [("seventh", "هفتم"), ("eighth", "هشتم")]:
        for i, _ in raw[key]:
            if (
                i + 1 < len(words)
                and spelling in words[i]
                and words[i + 1] in CATEGORIES["gen"]
            ):
                raw[key + "_gen"].append((i, i + 1))
    return raw


def chains(groups, keys, limit=192):
    """Earliest compatible continuation per first match, non-overlapping spans."""
    lists = [groups[k] for k in keys]
    if not all(lists):
        return
    for lead in lists[0]:
        out = [lead]
        for line in lists[1:]:
            j = bisect_right(line, (out[-1][1], 10**9))
            if j == len(line) or line[j][1] - lead[0] >= limit:
                break
            out.append(line[j])
        if len(out) == len(keys):
            yield tuple(out)


def loc(at, i):
    return "%d.%d" % at[i]


def row(k, label, w, at, spans, pad=6):
    a = spans[0][0]
    b = spans[-1][1]
    return dict(
        pin=k,
        kind=label,
        start=loc(at, a),
        end=loc(at, b),
        width=b - a + 1,
        words=" | ".join(loc(at, i) + "=" + " ".join(w[i : j + 1]) for i, j in spans),
        before=" ".join(w[max(a - pad, 0) : a]),
        after=" ".join(w[b + 1 : b + 1 + pad]),
    )


def write(path, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(
            sorted(
                rows,
                key=lambda r: (
                    r["pin"],
                    r["kind"],
                    tuple(map(int, r["start"].split("."))),
                ),
            )
        )


def range_at(at, a, b):
    return next(i for i, s in enumerate(at) if s[0] == a), max(
        i for i, s in enumerate(at) if s[0] == b
    )


def local(k, w, at, groups):
    rows = []
    left_edge, r = range_at(at, 737, 750)
    q = next(i for i, j in groups["mirror"] if left_edge <= i < r)
    a, b = range_at(at, 736, 736)
    stage = []
    for tag in [
        *map(str, range(1, 8)),
        *LANG,
        "gen",
        "eighth",
        "eight",
        "eight_chain",
        "seventh_gen",
        "eighth_gen",
        "mirror",
    ]:
        for t in groups[tag]:
            i, j = t
            purpose = None
            if a <= i < q:
                purpose = "before_reflections"
            elif q <= i <= r:
                purpose = "after_reflections"
            if purpose:
                rr = row(k, purpose, w, at, [t], 4)
                rr.update(
                    category=tag,
                    from_first_after_marker=i - q - 1 if i > q + 1 else "",
                    in_256=int(0 < i - (q + 1) <= 256),
                )
                rows.append(rr)
                if tag.isdigit() and rr["in_256"]:
                    stage.append((i, tag))
    order = list(dict.fromkeys(t for _, t in sorted(stage)))
    result = {
        "first_three_lexical": order[:3],
        "all_distinct_forms_in_window": order,
        "eighth_ordinal_after": sum(
            1
            for s in rows
            if s["kind"] == "after_reflections" and s["category"] == "eighth"
        ),
        "next_paragraph": at[left_edge][0],
        "end_of_paragraph_range": at[r][0],
        "reflections_of_rivers": loc(at, q),
        "end_256": loc(at, q + 1 + 256),
        "marker_end": loc(at, q + 1),
    }
    return rows, result


def compute(base, school, out):
    census = defaultdict(Counter)
    locs = []
    seqs = []
    details = []
    for k, w, at in corpus(base, school):
        panel = k[:2]
        tot = census[panel]
        tot.update(records=1, words=len(w))
        g = classify(w)
        if k == "BB00007":
            details, recheck = local(k, w, at, g)
        for label in (
            "phrase",
            "result",
            "eight_chain",
            "seventh_gen",
            "eighth_gen",
            "mirror",
        ):
            for span in g[label]:
                locs.append(row(k, label, w, at, [span]))
            tot[label] += len(g[label])
        for tag, keys in {
            "first_three": LANG[:3],
            "all_seven": LANG,
            "two_last": LANG[-2:],
            "last_reversed": LANG[-2:][::-1],
            "seven_and_eight": ("seventh_gen", "eight"),
            "eight_and_seven": ("eight", "seventh_gen"),
            "eight_and_eighth": ("eight", "eighth_gen"),
            "eighth_and_eight": ("eighth_gen", "eight"),
        }.items():
            n = 0
            for spans in chains(g, keys):
                n += 1
                seqs.append(row(k, tag, w, at, spans))
            tot[tag] += n
            tot[tag + "_records"] += int(n > 0)
    write(out / "sequences.csv", seqs)
    write(out / "positions.csv", locs)
    write(out / "kawthar.csv", details)
    data = dict(panels=census, continuation=recheck)
    save(out / "totals.json", data)
    return data


if __name__ == "__main__":
    compute(*(Path(a) for a in sys.argv[1:]), HERE)
