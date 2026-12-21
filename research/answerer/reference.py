"""Test whether a title and the words that follow distinguish two commentaries."""

from collections import Counter
from pathlib import Path
import re
import sys

from two_products import c, normalized, quran, MULTIPLY, ELEVEN, WAW, SIX
from openings import save

HERE = Path(__file__).resolve().parent
QST, ONE, TWO = "BB00076", "BB00032", "BB00654"
MARKER = 31
# Keep the articles, clitics and question spellings in the output.
PREFIX = "(?:[وف]?[بكل]?|[وف]?لل)"
TITLE = re.compile(
    r"(?<!\S)"
    + PREFIX
    + r"(?:ال)?تفسير(?:ي|ه)? *(?:ال)?(?:سور[ةهۃت]? *)?(?:ال)?(?:حمد|فاتح[هةۃ](?: *الكتاب)?|سبع *المثاني|ام *الكتاب|اول[يى] *القران)(?!\S)"
)
ASK = re.compile(PREFIX + r"(?:ال)?سا[ئي]ل")
REPLY = re.compile(PREFIX + r"(?:ال)?مجيب")
WORDS55 = re.compile(
    r"(?<!\S)" + PREFIX + r"(?:ال)?(?:55|خمس[هة]? *و *خمس[يو]ن|پنجاه *و *پنج)(?!\S)"
)
WORDS66 = re.compile(
    r"(?<!\S)" + PREFIX + r"(?:ال)?(?:66|ست[هة]? *و *ست[يو]ن|شصت *و *شش)(?!\S)"
)
# Include both normal verbal order and a fronted object with a resumptive pronoun.
DX = r"(?:[وف]? *)?"


def phrase(v, n):
    action = DX + "(?:قد *)?" + v + "(?:ها|ه)?"
    noun = DX + "(?:ال)?" + n
    return re.compile(
        r"(?<!\S)(?:" + action + " *" + noun + "|" + noun + " *" + action + r")(?!\S)"
    )


RAISE = phrase("رفع", "سما[ءئ]?")
SET = phrase("وضع", "ميزان")
CHECKS = {
    "eleven": ELEVEN,
    "waw": WAW,
    "six": SIX,
    "55": WORDS55,
    "66": WORDS66,
    "product": MULTIPLY,
}


def books(base):
    for code in ("BB", "BH"):
        for k, _, raw in c.inv.records(base, code):
            for p, s in enumerate(c.inv.paragraphs(raw), 1):
                yield k, p, s


def compare(ref, target):
    # Every left-maximal match, extended right to mismatch or end.
    for j, b in enumerate(target):
        if j + 6 > len(target):
            break
        for i, a in enumerate(ref):
            if a != b or (i and j and ref[i - 1] == target[j - 1]):
                continue
            n = 1
            while (
                j + n < len(target) and i + n < len(ref) and ref[i + n] == target[j + n]
            ):
                n += 1
            if n >= 6:
                yield i + 1, j + 1, n


def main(base, qfile, out):
    titles = []
    pairs = []
    counts = Counter()
    targets = {}
    ranks = []
    for k, p, raw in books(base):
        t = normalized(raw)
        if not t:
            continue
        cat = k[:2]
        counts[cat, "paragraphs"] += 1
        if (k, p) == (QST, MARKER) or k in (ONE, TWO, "BB00455", "BB00240"):
            targets[k, p] = t.split()
        if "تفسير" in t:
            for m in TITLE.finditer(t):
                titles.append(
                    dict(pin=k, p=p, start=1 + len(t[: m.start()].split()), title=m[0])
                )
        if "مجيب" not in t and "سائل" not in t and "سايل" not in t:
            continue
        words = t.split()
        qs = [i for i, s in enumerate(words) if ASK.fullmatch(s)]
        rs = [i for i, s in enumerate(words) if REPLY.fullmatch(s)]
        counts[cat, "ask"] += len(qs)
        counts[cat, "reply"] += len(rs)
        counts[cat, "both"] += int(bool(qs and rs))
        for i in qs:
            for j in rs:
                if abs(i - j) > 19:
                    continue
                a, b = words[i], words[j]
                pairs.append(
                    dict(
                        pin=k,
                        p=p,
                        question=i + 1,
                        response=j + 1,
                        distance=abs(j - i),
                        first="ask" if i < j else "reply",
                        ask=a,
                        reply=b,
                        exact=int(a in ("سائل", "السائل") and b in ("مجيب", "المجيب")),
                        same=int((a, b) == ("للسائل", "المجيب")),
                    )
                )
    ref = targets[QST, MARKER]
    start = next(
        t["start"] + len(t["title"].split()) - 1
        for t in titles
        if (t["pin"], t["p"]) == (QST, MARKER)
    )
    after = " ".join(ref[start:])
    cues = {name: [m[0] for m in pat.finditer(after)] for name, pat in CHECKS.items()}
    for (s, v), words in quran(qfile).items():
        targets["Q" + str(s), v] = words
    shared = []
    phrases = []
    for (k, p), words in targets.items():
        t = " ".join(words)
        for label, pattern in (("sky", RAISE), ("balance", SET)):
            for m in pattern.finditer(t):
                phrases.append(
                    dict(
                        pin=k,
                        p=p,
                        phrase=label,
                        start=1 + len(t[: m.start()].split()),
                        reading=m[0],
                    )
                )
        if k == QST:
            continue
        for x, y, n in compare(ref, words):
            shared.append(dict(pin=k, p=p, ref=x, target=y, words=n))
    for cat in ["BB", "BH"]:
        rows = [r for r in pairs if r["pin"][:2] == cat]
        nr = [r for r in titles if r["pin"][:2] == cat]
        ranks.append(
            dict(
                section=cat,
                paragraphs=counts[cat, "paragraphs"],
                titles=len(nr),
                title_works=len({r["pin"] for r in nr}),
                ask=counts[cat, "ask"],
                reply=counts[cat, "reply"],
                same_paragraph=counts[cat, "both"],
                within19=len(rows),
                exact=sum(t["exact"] for t in rows),
                same=sum(t["same"] for t in rows),
                ordered_same=sum(t["same"] and t["first"] == "ask" for t in rows),
                adjacent=sum(t["distance"] == 1 for t in rows),
            )
        )
    out.mkdir(exist_ok=True, parents=True)
    for name, rows in (
        ("titles", titles),
        ("speakers", pairs),
        ("control", ranks),
        ("echoes", phrases),
    ):
        c.write(out / (name + ".csv"), rows)
    save(
        out / "comparison.json",
        dict(title_end=start, after=len(ref) - start, cues=cues, shared=shared),
    )
    print(
        "Titles",
        len(titles),
        "pairs",
        len(pairs),
        "phrases",
        len(phrases),
        "shared",
        len(shared),
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
