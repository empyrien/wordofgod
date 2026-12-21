"""How often does a completion clause actually lead to the four names?

A matched unit is a start in text. One start contributes at most once
per comparison. Count list candidates without requiring a particular
title or continuation. Joined lexical words are a second sensitivity,
never replacements in the primary inventory.
"""

from collections import Counter, defaultdict
import re
import sys

from complete import NAMES, NOUN, VERBS, four, next_run
from crossed import LABELS
from echo import titles
from forecast import brl
from sources import article, works, save, table

GAPS = (0, 2, 6, 15)
STEMS = VERBS | {"تم", "ليتمم"}
WORD = {"كلمة", "كلمه"}
END = {"جامعه", "جامعة"}
PARTS = ("بانه هو", "انه هو", "هو")
ITEM = re.compile(r"(?:ال|وال|فال).{2,}")
JOIN = re.compile(r"(?:ليكمل|ليتمم?|يتم|وتم|ليصدق|يصدق)القول|تاكلم[هة]ٴ?(?:جامع[هة]ٴ?)?")


def clean(t):
    return t.rstrip("ٴء")


def cues(w):
    for i, t in enumerate(w):
        root = article(t)
        a = clean(w[i + 1]) if i + 1 < len(w) else ""
        j = i + 1
        if root in STEMS and a in NOUN:
            key = root + " " + a
        elif root == "تا" and a in WORD:
            if j + 1 < len(w) and clean(w[j + 1]) in END:
                j += 1
            key = "تا كلمه" + (" جامعه" if j == i + 2 else "")
        elif m := re.fullmatch("(ليكمل|ليتمم?|يتم|تم|ليصدق|يصدق)القول", root):
            key = m[1] + " القول"
            j = i
        else:
            continue
        yield i, j, key


def prefixes(w):
    """Count independent positions. Also keep bare huwa after a longer prefix."""
    for j, t in enumerate(w):
        if t not in ("هو", "وهو", "فهو", "بانههو", "انههو", "وانههو"):
            continue
        if t.endswith("ههو"):
            yield j, j, "بانه هو" if t.startswith("ب") else "انه هو"
            continue
        yield j, j, "هو"
        if j and article(w[j - 1]) in ("بانه", "انه") and t == "هو":
            yield j - 1, j, article(w[j - 1]) + " هو"


def list4(w, i):
    """Four definite nouns/adjectives linked by attached or separate waw."""
    if not ITEM.fullmatch(w[i]):
        return ()
    ps = [i]
    for _ in range(3):
        j = ps[-1] + 1
        if j >= len(w):
            return ()
        separate = w[j] == "و"
        if separate:
            j += 1
        if j >= len(w) or not w[j].startswith("ال" if separate else "وال") or not ITEM.fullmatch(w[j]):
            return ()
        ps.append(j)
    return ps


def earlier(labels, i):
    return "".join(role for j, role in labels if i - 40 <= j < i)


def site(x):
    w = x.w
    qa = list(titles(w))
    ls = []
    tags = []
    for i, t in enumerate(w):
        if t in LABELS and LABELS[t][0] in "1234":
            tags.append((i, LABELS[t][0]))
        elif article(t) in NAMES:
            tags.append((i, NAMES[article(t)]))
        if t.startswith(("ال", "وال", "فال")) and (ps := list4(w, i)):
            ls.append(("list", ps))
    return qa, ls, tags


def grams(w, qa):
    """Prefix-only leads ending from 0 to 15 words before the list."""
    for _, ps in qa:
        for n in (1, 2, 3, 4):
            for k in range(max(n, ps[0] - 15), ps[0] + 1):
                yield tuple(w[k - n : k])


def describe(x, tag, data, cnt):
    w = x.w
    qa, ls, labels = site(x)
    cues1 = list(cues(w))
    pr = list(prefixes(w))
    broad = list(four(w))
    cnt[tag + "/lists"].update(dict(standard=len(qa), generic=len(ls), works=1, words=len(w)))
    for order, ps in qa:
        i = ps[0]
        pre = earlier(labels, i)
        starts = [(j, k) for j, k in broad if i - 40 <= k[0] and k[-1] < i]
        preds = [(a, b, c) for a, b, c in cues1 if 1 <= i - b <= 15]
        ar = preds[-1] if preds else ("", "", "-")
        terms = [s for a, b, s in pr if b == i - 1]
        data["formula-sites"].append(
            [
                x.key,
                x.loc(i),
                order,
                pre,
                " ".join(j for j, _ in starts),
                ar[2],
                i - ar[1] if preds else "-",
                ",".join(terms),
                " ".join(w[max(0, i - 4) : i]),
            ]
        )
    for a, b, s in cues1:
        o, ps = next_run(qa, b, 15)
        _, any4 = next_run(ls, b, 15)
        pre = earlier(labels, a)
        z = [(i, j, t) for i, j, t in pr if 0 <= i - b - 1 <= 15]
        data["formula-cues"].append(
            [
                x.key,
                x.loc(a),
                s,
                " ".join(w[a : b + 1]),
                pre,
                o,
                x.loc(ps[0]) if ps else "",
                ps[0] - b if ps else "",
                x.loc(any4[0]) if any4 else "",
                ",".join(t + "+" + str(i - b - 1) for i, j, t in z),
            ]
        )
        for part in PARTS:
            for gap in GAPS:
                key = f"{tag}/cue/{s}/{part}/{gap}"
                cnt[key]["all"] += 1
                hits = [j for i, j, t in z if t == part and i - b - 1 <= gap]
                if hits:
                    cnt[key]["prefix"] += 1
                    cnt[key]["names"] += int(any(ps and ps[0] == j + 1 for j in hits))
                    cnt[key]["listed"] += int(any(any4 and any4[0] == j + 1 for j in hits))
    for i, j, s in pr:
        starts = [a for a, b, k in cues1 if 0 <= i - b - 1 <= 15]
        p = earlier(labels, min(starts) if starts else i)
        prior = "prior3+" if len(set(p)) >= 3 else "under3"
        group = "cue" if starts else "other"
        o, ps = next_run(qa, j, 16)
        _, any4 = next_run(ls, j, 16)
        for gap in GAPS:
            key = f"{tag}/{group}/{s}/{prior}/{gap}"
            cnt[key]["all"] += 1
            cnt[key]["names"] += int(bool(ps and ps[0] - j - 1 <= gap))
            cnt[key]["listed"] += int(bool(any4 and any4[0] - j - 1 <= gap))
        if ps or any4:
            data["formula-lists"].append(
                [
                    x.key,
                    x.loc(i),
                    s,
                    group,
                    p,
                    o,
                    ps[0] - j - 1 if ps else "",
                    any4[0] - j - 1 if any4 else "",
                    " ".join(w[b] for b in any4) if any4 else "",
                ]
            )
    # A sensitivity screen without spaces. Some Persian strings will
    # be internal word fragments e.g. the end of a plural, never hits.
    k = off = 0
    for m in JOIN.finditer("".join(w)):
        while off + len(w[k]) <= m.start():
            off += len(w[k])
            k += 1
        n = k
        end = off + len(w[k])
        while end < m.end():
            n += 1
            end += len(w[n])
        o, ps = next_run(qa, n, 15)
        data["formula-joined"].append(
            [
                x.key,
                x.loc(k),
                x.loc(n),
                m.group(),
                int((m.start() == off or w[k][: m.start() - off] in ("و", "ف")) and m.end() == end),
                int(any(a == k and b == n for a, b, _ in cues1)),
                o,
            ]
        )
    return qa


def main(path, volumes):
    data = defaultdict(list)
    cnt = defaultdict(Counter)
    keys = set()
    for x in works(path):
        if x.author != "BH":
            continue
        qa = describe(x, "BH", data, cnt)
        keys.update(grams(x.w, qa))
    for x in brl(volumes):
        if x.key == "prayers-meditations":
            describe(x, "PM", data, cnt)
    # All BH occurrences of every qualifying raw prefix. Keep only
    # aggregate controls, plus replicated leads, avoiding stray quotations.
    ends = {term[-1] for term in keys}
    match = defaultdict(Counter)
    docs = defaultdict(set)
    for x in works(path):
        if x.author != "BH":
            continue
        w = x.w
        qa = list(titles(w))
        for i, t in enumerate(w):
            if t not in ends:
                continue
            for n in range(1, min(4, i + 1) + 1):
                term = tuple(w[i + 1 - n : i + 1])
                if term not in keys:
                    continue
                r = match[term]
                r["starts"] += 1
                _, ps = next_run(qa, i, 16)
                if ps:
                    docs[term].add(x.key)
                    r["near"] += 1
                    r["within15"] += int(ps[0] - i <= 15)
                    r["immediate"] += int(ps[0] == i + 1)
    for k, m in match.items():
        n = len(k)
        label = f"BH/prefix/{n}"
        cnt[label]["tested"] += 1
        cnt[label]["repeats"] += int(m["starts"] >= 2)
        cnt[label]["perfect2"] += int(m["near"] == m["starts"] >= 2)
        cnt[label]["perfect4"] += int(m["near"] == m["starts"] >= 4)
        if m["near"] > 1:
            data["formula-prefixes"].append(
                [n, " ".join(k), m["starts"], m["near"], m["within15"], m["immediate"], len(docs[k])]
            )
    for key, h in {
        "formula-sites": "source at order pre40 lists cue distance prefix prior4",
        "formula-cues": "source at cue original pre40 names position distance list4 prefixes",
        "formula-lists": "source at prefix group pre40 names names_gap other_gap list",
        "formula-joined": "source start end string boundaries tokenized names",
        "formula-prefixes": "length prefix starts hits within15 immediate works",
    }.items():
        table(key + ".csv", h, data[key])
    save("variants.json", cnt)
    print({k: len(v) for k, v in data.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
