"""Sensitivity to attached prepositions, alif, obvious token joins and 27."""

import json, re, sys
from pathlib import Path
from transfer import sig, report, SEVEN

EXTRA_LETTER = re.compile(r"[وف]?[بك]?(?:ال)?(?:احرف|حرف|حروف)ا?")
# Retain three irregular strings separately. Interpret them only for this sensitivity audit.
PATCHES = {
    ("BB00020", 13, "حروف", "سبعقرار"),
    ("BB00020", 14, "ذاتحروف", "سبع"),
    ("BB00234", 13, "حروف", "لاسبع"),
}


def extended(k, i, j, w, joins=True):
    a, b = w[j : j + 2]
    if w[max(j - 2, 0) : j + 2] == ["بيست", "و", "هفت", "حرف"]:
        return False
    return bool(
        sig(a, b)
        or (EXTRA_LETTER.fullmatch(a) and SEVEN.fullmatch(b))
        or (EXTRA_LETTER.fullmatch(b) and SEVEN.fullmatch(a))
        or (joins and (k, i, a, b) in PATCHES)
    )


if __name__ == "__main__":
    data = report(sys.argv[1], selector=extended)
    Path(sys.argv[2]).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
