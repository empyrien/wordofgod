"""Stage 2 of the doubled-letter search: wider anchors and a lexicon of doubled words.

Usage: python3 stage2.py COLLECTION   (writes lexicon.json, stage2-votes.csv, stage2.json)
"""
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import doubled as d
from doubled import inventory, numbers, number_word, tabled, value, letters_with_marks, SHIFTS, WINDOW, ALLAH
import run as article_run

EXTRA = {"عدة", "عده", "عدته", "عدتها", "عدتهم"}


def anchor(t):
    if d.anchor(t):
        return True
    return isinstance(t, str) and (t in EXTRA or (t[0] in "وبفل" and t[1:] in EXTRA))


def stem_marks(raw):
    """Stem letters with shadda flags, prefix and article dropped as in stage 1; None for الله forms."""
    marks = letters_with_marks(raw)
    word = "".join(c for c, _ in marks)
    if not word or word in ALLAH or (word[0] in "وفبت" and word[1:] in ALLAH):
        return None
    if marks[0][0] in "وفبكل" and len(marks) > 3 and "".join(c for c, _ in marks[1:3]) == "ال":
        marks = marks[1:]
    if len(marks) > 3 and "".join(c for c, _ in marks[:2]) == "ال":
        marks = marks[2:]
        marks[0] = [marks[0][0], False]
    return marks


def seen_set():
    out = set()
    for path in HERE.parent.rglob("*"):
        if path.suffix in (".md", ".csv") and HERE not in path.parents:
            out |= {(p, int(k)) for p, k in article_run.LINK.findall(path.read_text(encoding="utf-8", errors="ignore"))}
    return out | {("BB00090", 18), ("BB00090", 19)}


def main(folder):
    # Pass 1: the lexicon.
    total, marked, forms = Counter(), Counter(), defaultdict(Counter)
    paras = []
    for pin, _, raw in inventory.records(folder):
        for k, text in enumerate(inventory.paragraphs(raw), 1):
            row = d.tokenize(text)
            paras.append((pin, k, row))
            for t, r in row:
                if not isinstance(t, str):
                    continue
                m = stem_marks(r)
                if not m:
                    continue
                stem = "".join(c for c, _ in m)
                total[stem] += 1
                flags = tuple(f for _, f in m)
                if any(flags):
                    marked[stem] += 1
                    forms[stem][flags] += 1
    lex = {}
    for stem, n in marked.items():
        if n >= 3 and n * 2 >= total[stem] and value(stem):
            flags = forms[stem].most_common(1)[0][0]
            once = value(stem)
            twice = once + sum(value(c) for c, f in zip(stem, flags) if f)
            if twice != once:
                lex[stem] = (once, twice, n, total[stem])
    (HERE / "lexicon.json").write_text(json.dumps({"stems": len(lex), "lexicon": {s: dict(once=v[0], twice=v[1], marked=v[2], occurrences=v[3]) for s, v in sorted(lex.items())}}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    # Pass 2: the windows.
    first = {(r["pin"], int(r["paragraph"]), r["stem"], int(r["number"])) for r in csv.DictReader(open(HERE / "votes.csv", encoding="utf-8"))}
    first_keys = {(r["author"], r["stem"], int(r["number"])) for r in csv.DictReader(open(HERE / "votes.csv", encoding="utf-8"))}
    seen = seen_set()
    votes, chance, counts = defaultdict(list), defaultdict(set), Counter()
    for pin, k, row in paras:
        author = pin[:2]
        sample = "seen" if (pin, k) in seen or tabled(pin, k) else "main"
        idx = [i for i, (t, _) in enumerate(row) if anchor(t)]
        if not idx:
            continue
        span = sorted({j for i in idx for j in range(max(0, i - WINDOW), min(len(row), i + WINDOW + 1))})
        segs, seg = [], []
        for j in span:
            if seg and j != seg[-1] + 1:
                segs.append(seg)
                seg = []
            seg.append(j)
        if seg:
            segs.append(seg)
        for seg in segs:
            win = [row[j][0] for j in seg]
            counts[sample, author, "windows"] += 1
            nums = numbers(win)
            if not nums:
                continue
            counts[sample, author, "windows with a number"] += 1
            for j in seg:
                t, r = row[j]
                if not isinstance(t, str) or anchor(t) or number_word(t):
                    continue
                dd = d.doubled_word(r)
                if dd and dd[0] == "allah":
                    group, stem, once, twice = dd
                else:
                    m = stem_marks(r)
                    if not m:
                        continue
                    stem = "".join(c for c, _ in m)
                    if stem not in lex:
                        continue
                    group, (once, twice) = "lexicon", lex[stem][:2]
                g = "allah" if group == "allah" else sample
                for form, v in (("once", once), ("twice", twice)):
                    if v in nums:
                        votes[g, author, stem, v, form].append((pin, k, t, " ".join(str(x[0]) if isinstance(x, tuple) else x for x in win)))
                    for s in SHIFTS:
                        if v + s in nums:
                            chance[g, author, form, s].add((stem, v + s))
    rows = []
    for (g, author, stem, v, form), places in sorted(votes.items()):
        pin, k, token, text = places[0]
        new = (author, stem, v) not in first_keys
        rows.append(dict(sample=g, author=author, word=token, stem=stem, number=v, form=form, places=len(places),
                         read_in_stage1="no" if new else "yes", pin=pin, paragraph=k, link=inventory.link(pin, k),
                         window=text, all_places="; ".join(f"{p} ¶{q}" for p, q, *_ in places)))
    summary = {"lexicon stems": len(lex), "counts": {" / ".join(key): n for key, n in sorted(counts.items())}, "votes": {}, "chance": {}}
    for g in ("main", "seen", "allah"):
        for author in ("BB", "BH"):
            for form in ("once", "twice"):
                key = f"{g} / {author} / {form}"
                summary["votes"][key] = sum(1 for r in rows if (r["sample"], r["author"], r["form"]) == (g, author, form))
                summary["chance"][key] = round(sum(len(chance[g, author, form, s]) for s in SHIFTS) / len(SHIFTS), 2)
    summary["new votes to read"] = sum(1 for r in rows if r["read_in_stage1"] == "no")
    (HERE / "stage2.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(HERE / "stage2-votes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
