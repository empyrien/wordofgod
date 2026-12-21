"""Reviewable index of the spelled-out name of hamza. Positions count from one."""

import re
import sys
from pathlib import Path
from inclusion import readings, HERE, write

sys.path.insert(0, str(HERE.parent / "third-word"))
from passages import normalized  # noqa: E402

# Keep even false friends and headings. Every candidate can be checked in context.
H = re.compile("همز")
WITH = re.compile(
    r"[وف]?(?:ب|با|مع|همراه|بدون|دون|بي|بغير|غير|الا|بلا|سوي|عدا|نزد|بحذف|بحساب|حذف|اسقاط|باسقاط|سقوط|طرح|تنزيل|بطرح|ترك|بترك|محذوف[هة]?|حذفش|منهاي|ناقص|نقص|زايد|زائد)(?:ال)?$"
)
PREFIX = re.compile(
    r"^[وف]?(?:بدون|دون|بي|غير|بغير|بلا|مع|ب|با|الا|سوي|حذف|بحذف|طرح|ترك)(?:ال)?همز"
)
COUNT = re.compile(
    r"(?:عدد|تعداد|اعداد|رقم|ارقام|حسب|حساب|محسوب|شمار|قيم[تةه]|ابجد|جمل|استنطاق|يساوي|مساوي|يقابل|مقابل|تطابق|مطابق|انطباق|موافق|معادل|يعادل|منطبق|مقدار|متساوي|برابر|ارزش)"
)


def find(words):
    def positive(a, b):
        return bool(PREFIX.search(b) or (a and WITH.fullmatch(a)))

    for i, w in enumerate(words):
        if not H.search(w):
            continue
        left = words[i - 1] if i else ""
        operation = positive(left, w)
        counts = [
            j
            for j in range(max(0, i - 32), min(i + 33, len(words)))
            if words[j].isdecimal() or COUNT.search(words[j])
        ]
        j = min(counts, key=lambda j: (abs(j - i), j)) if counts else None
        yield dict(
            position=i + 1,
            word=w,
            previous=left,
            operation=int(operation),
            cue=words[j] if j is not None else "",
            distance=j - i if j is not None else "",
            candidate=int(operation and j is not None),
            context=" ".join(words[max(0, i - 16) : i + 17]),
        )


def compute(base, out):
    hits = []
    for k, family, paras in readings(base):
        for p, s in paras:
            text = normalized(s)
            if "همز" not in text:
                continue
            for hit in find(text.split()):
                hits.append(
                    dict(
                        pin=k,
                        main=family,
                        omitted_from_main=int(k != family),
                        paragraph=p,
                        **hit,
                    )
                )
    hits.sort(key=lambda r: (r["pin"], r["paragraph"], r["position"]))
    write(out / "hamza.csv", hits)
    return hits


if __name__ == "__main__":
    compute(Path(sys.argv[1]), HERE)
