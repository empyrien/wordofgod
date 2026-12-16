"""Check paragraphs that could gloss the names or the selected triples."""

import sys, re, json
from pathlib import Path
from collections import Counter
from stage import read
from after import FORMS

NAMES = {
    **FORMS,
    "writtenH": r"(?:ال)?حسين ?علي",
    "writtenM": r"علي ?محمد",
    "writtenN": r"علي ?نبيل",
}
PATTERNS = {a: re.compile(r"(?<!\w)[وبلف]?" + reg + r"(?!\w)") for a, reg in NAMES.items()}
CLUE = re.compile(
    r"اسم|نام|حرف|حروف|مدل|دلال|مشعر|اشار|يدل|تدل|رمز|معني|مراد|عدد|عبارت|يشار|يشير|تشير|مقصود"
)
THREE = re.compile(
    r"(?<!\w)[وبلف]?(?:ال)?(?:حا[ء]?|ح) (?:و ?)?(?:ال)?(?:يا[ء]?|ي) (?:و ?)?(?:ال)?(?:نون|ن)\b|(?<!\w)[وبلف]?(?:ال)?(?:عين|ع) (?:و ?)?(?:ال)?(?:دال|د) (?:و ?)?(?:ال)?(?:ميم|م)\b"
)
NUM = r"(?:ثماني?[هة]? و ?ست[يو]ن|ست[يو]ن و ?ثمان\w*|شصت و ?هشت|عدد حين|سنه حين|سنة حين|حروف حين|اسم حين|كلمه حين|كلمة حين|لفظ حين|حرف حين)"
TIME = re.compile(r"(?<!\w)[وبلف]?(?:ال)?(?:حين|عدم)\b")
NUMBER = re.compile(r"(?<!\w)[وبلف]?" + NUM + r"\b")


def run(cache, debug=None):
    by = Counter()
    hits = []
    named = []
    for k, i, t in read(cache):
        if not any(
            x in t
            for x in ["علي", "حسين", "نون", "ميم", "حين", "ستين", "ستون", "شصت", " ح ", " ع "]
        ):
            continue
        if NUMBER.search(t) or THREE.search(t):
            hits.append([k, i, bool(NUMBER.search(t)), bool(THREE.search(t))])
            if debug:
                print("spelling or number", k, i, t[:150], file=debug)
        if not "علي" in t or not any(x in t for x in ["حسين", "محمد", "نبيل"]):
            continue
        m = {a: p.search(t) for a, p in PATTERNS.items() if p.search(t)}
        if not m:
            continue
        by["paragraphs"] += 1
        if not CLUE.search(t):
            continue
        by["with_clue"] += 1
        outcomes = sorted(set(TIME.findall(t)))
        by["with_time_or_absence"] += int(bool(outcomes))
        by["with_spelling_or_number"] += int(bool(THREE.search(t) or NUMBER.search(t)))
        named.append([k, i, sorted(m), outcomes])
        if debug:
            pos = next(iter(m.values()))
            print(
                k,
                i,
                ",".join(m),
                outcomes,
                t[max(0, pos.start() - 49) : pos.end() + 82],
                file=debug,
            )
    return dict(counts=by, spelling_or_number=hits, with_clue=named)


if __name__ == "__main__":
    debug = open(sys.argv[3], "w", encoding="utf8") if len(sys.argv) > 3 else None
    Path(sys.argv[2]).write_text(
        json.dumps(run(sys.argv[1], debug), ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
