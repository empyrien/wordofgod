"""Compare the occurrence of a time expression inside and outside the Tablet."""

import json, sys, re
from collections import Counter
from pathlib import Path
from itertools import product
from transfer import labels, SUBJECTS, COMPONENTS, select, val
from extended import extended
from stage import read
from partners import alpha

TABLET = "BH05909"
SIGN = "حروف السبع"
FORMS = {
    "AliMuhammad": r"(?:علي قبل (?:از )?(?:ال)?محمد|(?:ال)?محمد بعد (?:از )?علي)",
    "AliNabil": r"(?:علي قبل (?:از )?(?:ال)?نبيل|(?:ال)?نبيل بعد (?:از )?علي)",
    "HusaynAli": r"(?:(?:ال)?حسين قبل (?:از )?علي|علي بعد (?:از )?(?:ال)?حسين)",
}
FORM_PATTERNS = {k: re.compile(r"(?<!\w)[وبلف]?" + p + r"(?!\w)") for k, p in FORMS.items()}


def summarize(texts):
    d = Counter()
    endings = Counter()
    for k, rows in texts.items():
        c = Counter()
        for w in rows:
            c["words"] += len(w)
            c["paragraphs"] += int(bool(w))
            for j, s in enumerate(w):
                if s == "حين":
                    c["hin"] += 1
                    if j == len(w) - 1:
                        c["hin_at_end"] += 1
                    if j and w[j - 1] == "بعد":
                        c["after_hin"] += 1
                if s == "عدم":
                    c["adam"] += 1
                if j >= 2 and w[j - 2 : j] == ["اقل", "من"]:
                    endings[s] += 1
                    c["less_than"] += 1
                    if s == "حين":
                        c["less_than_hin"] += 1
                        if j == len(w) - 1:
                            c["formula_at_end"] += 1
                        if any("فكر" in x for x in w[max(0, j - 18) : j - 2]):
                            c["reflection_in_16_before"] += 1
        d.update(c)
        for field in c:
            if c[field]:
                d["works_" + field] += 1
    return {
        **dict(sorted(d.items())),
        "works": len(texts),
        "top_endings": sorted(endings.items(), key=lambda s: (-s[1], s[0]))[:15],
    }


def evidence(words):
    out = {}
    c = Counter(words)
    for a, (_, goal) in SUBJECTS.items():
        groups, _ = labels(a)
        out[a] = dict(
            observed=c[goal],
            better=sum(len(v) for s, v in groups.items() if c[s] > c[goal]),
            tied=sum(len(v) for s, v in groups.items() if c[s] == c[goal]),
            positive={s: c[s] for s in sorted(groups) if c[s]},
        )
    return out


def constraints(fours):
    by_value = sorted(s for s in COMPONENTS if val(s) == val("نبيل"))
    four = sorted(s for s in fours if val(s) == val("نبيل"))
    fits = sorted(s for s in four if s[0] == "م" and s[-1] == "د")
    all_math = sorted(
        "م" + i + j + "د"
        for i, j in product(alpha, repeat=2)
        if val("م" + i + j + "د") == val("نبيل")
    )
    candidates = sorted(
        "ح" + i + j + "ن"
        for i, j in product(alpha, repeat=2)
        if val("ح" + i + j + "ن") == val("حسين")
    )
    return dict(
        components_with_value=by_value,
        components_with_value_and_length=[s for s in by_value if len(s) == 4],
        components_with_slots=[s for s in by_value if s in fits],
        four_letter_types=len(fours),
        value_matches=len(four),
        forms_with_value=four,
        attested_slots={s: fours[s] for s in fits},
        pure_arithmetic=all_math,
        exploratory_husayn_arithmetic=candidates,
        exploratory_husayn_tokens={s: fours[s] for s in candidates if fours[s]},
    )


def study(cache):
    docs = {}
    starts = {}
    named = {a: [] for a in FORMS}
    fours = Counter()
    for k, i, t in read(cache):
        w = t.split()
        rows = docs.setdefault(k, [])
        if "سبع" in t or "هفت" in t:
            for j in range(len(w) - 1):
                if extended(k, i, j, w):
                    starts.setdefault(k, []).append((len(rows), j + 2, i))
        if "قبل" in t or "بعد" in t:
            for h, pat in FORM_PATTERNS.items():
                for m in pat.finditer(t):
                    named[h].append((k, i, m.group()))
        rows.append(w)
        fours.update(s for s in w if len(s) == 4)
    out = {"names": named, "constraints": constraints(fours)}
    nwords = {k: sum(map(len, rows)) for k, rows in docs.items()}
    l = nwords[TABLET]
    tablet = docs[TABLET]
    offset, p, n = starts[TABLET][0]
    assert " ".join(tablet[offset][p - 2 : p]) == SIGN
    rest = [tablet[offset][p:]] + tablet[offset + 1 :]
    all_words = [s for w in tablet for s in w]
    later = [s for w in rest for s in w]
    out["tablet"] = dict(
        total=l,
        signal_para=n,
        signal_end=l - len(later),
        hin_word_numbers=[i + 1 for i, s in enumerate(all_words) if s == "حين"],
        intervening_words=[i for i, s in enumerate(later) if s == "حين"],
        whole=evidence(all_words),
        remainder=evidence(later),
        readings={
            s: [val(s.replace(" ", "")), select(s), val(select(s))]
            for s in ["علي محمد", "علي نبيل", "حسين علي"]
        },
    )
    for author in ["BB", "BH"]:
        rows = {k: pp for k, pp in docs.items() if k[:2] == author and k != TABLET}
        signalled = {k: t for k, t in rows.items() if k in starts}
        later = {}
        for k, t in signalled.items():
            h, y, _ = starts[k][0]
            later[k] = [t[h][y:]] + t[h + 1 :]
        groups = dict(
            other=rows,
            similar_length={
                k: t for k, t in rows.items() if l <= 2 * nwords[k] and nwords[k] <= 2 * l
            },
            signalled=signalled,
            after_first_signal=later,
        )
        for a, positions in named.items():
            pins = {h[0] for h in positions}
            groups[a] = {k: t for k, t in rows.items() if k in pins}
        together = (groups["AliMuhammad"].keys() | groups["AliNabil"].keys()) & groups[
            "HusaynAli"
        ].keys()
        groups["both"] = {k: rows[k] for k in sorted(together)}
        out[author] = {key: summarize(values) for key, values in groups.items()}
        out[author]["both_other_ids"] = sorted(together)
    return out


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(
        json.dumps(study(sys.argv[1]), ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
