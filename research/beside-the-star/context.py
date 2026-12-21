"""Audit the exact complement of a gap in two original-language panels."""

import re
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "a-line-across-the-page"))
from junction import c, save, fold, join_waw  # noqa: E402

GAP = re.compile(r"\[[\s.·…?؟\-ـ_]*[.·…?؟\-ـ_][\s.·…?؟\-ـ_]*\]")
LEFT = "فيك لم"
RIGHT = "ذكر الا ذكره"
LINGER = "لان فيك لم يبق ذكر الا ذكره"
TEXT = "فلا المفر الا وان انزل بفنائك ولا المهرب الا وان الوذ بجنابك " + LINGER
STOPS = "كل اركانها"
STRAY = "اليوم اول"
CHOICES = ("", "يبق", "يبقي", "يكن", "يبق من")


def contexts(words):
    result = []
    for i, t in enumerate(words):
        if t not in ("لم", "ولم", "فلم"):
            continue
        left = words[max(0, i - 1) : i] == ["فيك"]
        lengths = (
            [
                n
                for n in range(len(words) - i - 3)
                if words[i + n + 1 : i + n + 4] == RIGHT.split()
            ]
            if "ذكر" in words[i + 1 :]
            else []
        )
        right = min(lengths, default=None)
        if not left and right is None:
            continue
        result.append(
            dict(
                index=i + 1,
                particle=t,
                left=int(left),
                first=words[i + 1] if i + 1 < len(words) else "-",
                right_offset=("" if right is None else right),
                between=(
                    "" if right is None else " ".join(words[i + 1 : i + right + 1])
                ),
                excerpt=" ".join(words[max(0, i - 3) : i + 10]),
            )
        )
    return result


def run(base, out):
    summary = {}
    candidates, brackets, refs = [], [], []
    for prefix in ("BB", "BH"):
        counts = Counter()
        terms = [
            STOPS,
            STRAY,
            "فلا المفر الا",
            "الوذ بجنابك",
            "ولا المهرب الا",
            "المهرب الا",
            "انزل بفنائك",
            RIGHT,
            LINGER,
            TEXT,
        ]
        terms += [LEFT + " " + s for s in CHOICES[1:]]
        terms += ["لم " + s for s in CHOICES[1:]]
        terms += ["لم يبق ذكر", "لم يكن ذكر", "لم يبقي ذكر", "لم يبق من ذكر", "لم"]
        terms += ["لم " + s + " " + RIGHT for s in CHOICES]
        terms = list(dict.fromkeys(join_waw(t) for t in terms))
        for k, _, raw in c.inv.records(base, prefix):
            counts["records"] += 1
            for p, txt in enumerate(c.inv.paragraphs(raw), 1):
                counts["paragraphs"] += 1
                gaps = list(GAP.finditer(txt))
                if gaps:
                    counts["bracketed_paragraphs"] += 1
                    counts["bracketed_spots"] += len(gaps)
                    for m in gaps:
                        brackets.append(
                            dict(
                                record=k,
                                paragraph=p,
                                start=m.start() + 1,
                                marker=m.group(),
                                before=" ".join(fold(txt[: m.start()]).split()[-3:]),
                                after=" ".join(fold(txt[m.end() :]).split()[:3]),
                            )
                        )
                # Splitting the text prevents a real bracketed gap from creating a hit for zero words.
                for j, s in enumerate(GAP.split(txt), 1):
                    z = join_waw(s)
                    if not z:
                        continue
                    if "لم" in z:
                        for entry in contexts(z.split()):
                            candidates.append(
                                dict(record=k, paragraph=p, block=j, **entry)
                            )
                    if not any(
                        test in z
                        for test in [
                            "المفر",
                            "فنا",
                            "جنب",
                            "جناب",
                            "ذكر",
                            "فيك",
                            "المهرب",
                            "اركان",
                            "اليوم",
                            "لم",
                        ]
                    ):
                        continue
                    for term in terms:
                        if term not in z:
                            continue
                        hits = sum(
                            1
                            for _ in re.finditer(
                                "(?<!\\S)" + re.escape(term) + "(?!\\S)", z
                            )
                        )
                        if hits:
                            counts[term] += hits
                            if term not in (
                                "لم",
                                "لم يبق",
                                "لم يكن",
                                "لم يبقي",
                                "لم يبق من",
                            ):
                                refs.append(
                                    dict(
                                        record=k,
                                        paragraph=p,
                                        block=j,
                                        phrase=term,
                                        hits=hits,
                                    )
                                )
        cc = [r for r in candidates if r["record"].startswith(prefix)]
        before = [r for r in cc if r["left"] and r["particle"] == "لم"]
        summary[prefix] = {
            "scope": {key: v for key, v in counts.items() if key not in terms},
            "after_fika_lam": dict(Counter(r["first"] for r in before)),
            "all_lam_to_right_distances": dict(
                sorted(
                    Counter(
                        r["right_offset"]
                        for r in cc
                        if r["particle"] == "لم" and r["right_offset"] != ""
                    ).items()
                )
            ),
            "both_side_distances": [
                [r["record"], r["paragraph"], r["right_offset"]]
                for r in before
                if r["right_offset"] != ""
            ],
            "term_hits": {t: counts[t] for t in terms},
        }
    c.write(
        out / "continuations.csv",
        candidates,
        [
            "record",
            "paragraph",
            "block",
            "index",
            "particle",
            "left",
            "first",
            "right_offset",
            "between",
            "excerpt",
        ],
    )
    c.write(out / "brackets.csv", brackets)
    c.write(out / "fragments.csv", refs)
    save(out / "survey.json", summary)
    return summary


if __name__ == "__main__":
    run(Path(sys.argv[1]), HERE)
