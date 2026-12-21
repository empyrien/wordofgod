"""Preliminary alignment. Use official_audit.py for confirmed local comparisons.
Collate the tablet openings in one published collection with catalogue data.
Keep short differences and locations. Use the document IDs, not web order.
"""

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
import re, sys
from stage import normalize, paragraphs, records
from circle_text import conjunctions
from number_lookup import write

DIGEST = "238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7"
SOURCE = "https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml"
INIT = "الم المص الر المر كهيعص طه طسم طس يس ص حم عسق حمعسق ق ن".split()
NEXT = {"ص": "والقران", "ق": "والقران", "ن": "والقلم"}
MARK = ("بسم", "الله")


def joined(raw):
    return tuple(conjunctions(normalize(raw)).split())


def parse(path):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError(
            "Different BRL source. Use the file specified or review the new version."
        )
    tree = ET.fromstring(data)
    for root in tree.iter():
        if root.get("class") != "xc dd":
            continue
        ids = [a.get("id") for a in root.iter() if a.get("class") == "sf"]
        blocks = []
        for p in root.iter():
            if p.tag.endswith("}p"):
                w = joined("".join(p.itertext()))
                if w:
                    blocks.append(w)
        assert blocks and ids
        yield ids, blocks


def partial(folder):
    index = defaultdict(set)
    books = {}
    texts = defaultdict(set)
    for k, m, raw in records(Path(folder), "BH"):
        ids = re.findall(r"bahai[.]org/r/(\d+)[^>]*>BRL_DA#", m["Publications"])
        words = tuple(v for p in paragraphs(raw) for v in joined(p))
        books[k] = words
        for t in ids:
            index[t].add(k)
        for i in range(0, min(20, len(words) - 8)):
            if i in (0, 4, 5, 6, 7) or not ids:
                texts[words[i : i + 9]].add(k)
    return books, index, texts


def opening(w):
    return (
        w[:2] == MARK
        and len(w) >= 4
        and all(s.startswith("ال") and 4 <= len(s) <= 13 for s in w[2:4])
        and (len(w) == 4 or not w[4].startswith("ال"))
    )


def spell(w):
    return "".join(w)


def after(w):
    if not w:
        return {}
    t = w[0]
    return dict(
        raw=t,
        chars=len(t),
        one=len(t) == 1,
        initial=t in INIT,
        waw=len(w) > 1 and w[1].startswith("و"),
        article=len(w) > 1 and w[1].startswith("وال"),
        matches=NEXT.get(t) == (w[1] if len(w) > 1 else None) if t in NEXT else None,
    )


def before(w):
    return [i for i in range(1, min(8, len(w))) if w[i : i + 2] == MARK and len(w[i - 1]) == 1]


def locate(official, inventory):
    # Locate the nearby span by its eight succeeding tokens, leaving candidate
    # insertions in the prior text on either side. No change is imputed.
    if official[:12] == inventory[:12]:
        return 0, 0
    for i in range(min(14, len(official) - 7)):
        for j in range(min(14, len(inventory) - 7)):
            if official[i : i + 8] == inventory[j : j + 8]:
                # Do not stop before the invocation itself.
                if i == j and i < 4 and official[:12] != inventory[:12]:
                    continue
                return i, j
    return None


def choose(w, ids, index, texts):
    group = set()
    for ident in ids:
        group.update(index[ident])
    if len(group) == 1:
        return next(iter(group)), "id"
    votes = Counter()
    for i in range(min(len(w) - 8, 20)):
        key = w[i : i + 9]
        hits = texts.get(key, set())
        if len(hits) == 1:
            votes.update(hits)
    if votes:
        order = votes.most_common(2)
        if len(order) < 2 or order[0][1] > order[1][1]:
            return order[0][0], "text"
    return None, "unresolved"


def doubles(w):
    x = []
    for i, t in enumerate(w):
        for letter in ("بعد", "قبل"):
            if t not in (letter, "و" + letter, "ف" + letter):
                continue
            if i and t == letter and w[i - 1] in (letter, "و" + letter, "ف" + letter):
                continue
            j = i + 1
            while j < len(w) and w[j] == letter:
                j += 1
            if j - i >= 2:
                x.append([letter, j - i, i + 1])
    return x


def changes(u, v):
    # Character differences between the two opening strings, and five letters
    # on each side of the four-word boundary. Ignore the following displacement.
    def difference(a, b):
        i = 0
        while i < min(len(a), len(b)) and a[i] == b[i]:
            i += 1
        j = 0
        while j < min(len(a), len(b)) - i and a[-j - 1] == b[-j - 1]:
            j += 1
        return dict(
            start=i + 1,
            ref=a[i : len(a) - j][:30],
            inventory=b[i : len(b) - j][:30],
            d=len(a) - len(b),
        )

    anchor = locate(u, v)
    if not anchor:
        return dict(aligned=False)
    i, j = anchor
    if i == j == 0:
        return dict(aligned=True, exact=True)
    a = spell(u[:i])
    b = spell(v[:j])
    if a == b:
        return dict(aligned=True, exact=True, word_boundary=True)
    d = difference(a, b)
    stop = len(spell(u[:4]))
    return dict(aligned=True, exact=False, at_boundary=abs(d["start"] - 1 - stop) <= 5, **d)


def analyze(folder, src):
    books, index, texts = partial(folder)
    matching = Counter()
    stats = defaultdict(Counter)
    report = []
    gaps = []
    oaths = []
    modes = defaultdict(list)
    align = []
    pairs = []
    used = []
    for ids, parts in parse(src):
        w = sum(parts, ())
        k, way = choose(w, ids, index, texts)
        p = books.get(k, ())
        base = dict(anchor=ids[0], k=k, match=way)
        matching[way] += 1
        used.append(k)
        dv = doubles(w)
        dp = doubles(p)
        if dv or dp:
            pairs.append(dict(base, brl=dv, pi=dp))
        if w[:2] == MARK or p[:2] == MARK:
            if p:
                delta = changes(w, p)
                if not delta.get("exact") or delta.get("word_boundary") or w[:4] != p[:4]:
                    gaps.append(dict(base, result=delta, brl=w[:7], pi=p[:7]))
                else:
                    matching["first_equal"] += 1
            else:
                matching["no_pair"] += 1
        for source, line in [("reference", w), ("inventory", p)]:
            if not line:
                continue
            if before(line):
                align.append(dict(base, source=source, positions=before(line), text=line[:10]))
            cue = line[:2] == MARK
            stage = ["no_formula"] if not cue else ["unfiltered"]
            if cue and opening(line):
                stage.append("two_terms")
            m = len(spell(line[:4])) if cue else 0
            tail = after(line[4:] if cue else line)
            if source == "reference":
                for off in range(min(12, len(line) - 1)):
                    if line[off] in NEXT:
                        oaths.append(
                            dict(
                                base,
                                word=off + 1,
                                following=line[off + 1],
                                correct=line[off + 1] == NEXT[line[off]],
                                letter=line[off],
                                cue=cue,
                            )
                        )
            if (
                source == "inventory"
                and opening(line)
                and m == 18
                and line[4:5]
                and line[4].startswith("و")
            ):
                modes["suggested"].append(dict(base, pi=line[:6], brl=w[:7]))
            if not tail:
                continue
            for st in stage:
                h = source + "." + st
                cnt = stats[h]
                cnt["n"] += 1
                size = str(m)
                cnt[size] += 1
                if tail["one"]:
                    cnt[size + ".single"] += 1
                if tail["initial"]:
                    cnt[size + ".initial"] += 1
                if tail["waw"] and tail["initial"]:
                    cnt[size + ".followed_waw"] += 1
                if (tail["initial"] or tail["one"]) and m + tail["chars"] == 19:
                    cnt["complement"] += 1
                if source == "reference" and (
                    tail["one"] or tail["initial"] or st == "two_terms" and 14 <= m <= 18
                ):
                    report.append(
                        dict(
                            base,
                            group=st,
                            size=m,
                            own_line=len(parts[0]) == 4,
                            words=line[:7],
                            details=tail,
                        )
                    )
        for n, tok in enumerate(parts):
            if n == 0:
                continue
            if tok[0] in NEXT and len(tok) > 1:
                modes["paragraphs"].append(
                    dict(base, number=n + 1, first=tok[:3], correct=tok[1] == NEXT[tok[0]])
                )
    assert len(used) == 876
    matching["distinct_records"] = len(set(used) - {None})
    all_candidates = []
    for k, v in books.items():
        if opening(v) and len(spell(v[:4])) == 18 and v[4:5] and v[4].startswith("و"):
            all_candidates.append(dict(k=k, seen=k in used, head=v[:6]))
    print(dict(matching), len(gaps), len(report), len(all_candidates))
    return dict(
        source=SOURCE,
        digest=DIGEST,
        matched=matching,
        stats=stats,
        observations=report,
        variants=gaps,
        detached=oaths,
        other=modes,
        before=align,
        proposals=all_candidates,
        repeated=pairs,
    )


if __name__ == "__main__":
    write(analyze(*sys.argv[1:3]), sys.argv[3])
