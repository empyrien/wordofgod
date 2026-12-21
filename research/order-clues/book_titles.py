"""The scope of headings and quotations in the pinned Book of Names.
This file identifies comparable headings without looking for numerical matches.
"""

import csv, json, sys, re
from collections import Counter, defaultdict
from pathlib import Path
from stage import records, paragraphs, normalize
from circle_text import conjunctions, quran
from number_lookup import write
from remaining import Q, reword

NAME = "BB00003"
TEMPLATE = re.compile(r"\[واحد\s+(\d+)\s+باب\s+(\d+)(?:\s+([^ ]+))?\s*\]")
MAP = Path(__file__).with_name("quran-title-roots.tsv")
WORDS = {
    "letters_khls": r"خلص",
    "all_khls": r"خل[ا]?ص",
    "ikhlas": r"اخلاص",
    "samad": r"صمد",
    "al_akhlas": r"الاخلص",
    "tawhid": r"توحيد",
    "remaining": r"(?:^| )باقيا بعد كل شيء(?= |$)",
    "thereafter": r"(?:^| )بعد كل شيء(?= |$)",
    "before": r"(?:^| )قبل كل شيء(?= |$)",
    "quote": r"(?:^| )" + " ".join(Q) + r"(?= |$)",
    "first_verse": r"(?:^| )[وف]?قل هو الله احد(?= |$)",
    "last_verse": r"(?:^| )ولم يكن له كفوا احد(?= |$)",
    "full_q": r"(?:^| )[وف]?قل هو الله احد الله الصمد " + " ".join(Q) + r"(?= |$)",
    "name_formula": r"(?:^| )[وف]?بسم الله الاخلص الاخلص(?= |$)",
}
PATTERNS = {a: re.compile(s) for a, s in WORDS.items()}


def heads(folder):
    k, meta, raw = next(records(Path(folder), NAME))
    text = paragraphs(raw)
    rows = []
    for i, t in enumerate(text, 1):
        hit = TEMPLATE.fullmatch(t)
        if hit:
            rows.append((i, int(hit[1]), int(hit[2]), normalize(hit[3] or "")))
        else:
            assert not t.startswith("[واحد"), (i, t[:50])
    sizes = [x[0] - 1 for x in rows[1:]] + [len(text)]
    return [(p, e, g, i, n) for (p, g, i, n), e in zip(rows, sizes)], text


def title_set(headings, path):
    quran(path, "json")  # Require the same published name list.
    q = {c["id"]: c["name"] for c in json.loads(Path(path).read_text(encoding="utf8"))}
    names = defaultdict(list)
    for p, e, g, i, n in headings:
        if n:
            names[n].append(p)
    keys = defaultdict(list)
    for n, v in names.items():
        if len(n) == 4 and n[0] == "ا":
            keys[n[1:]].extend(v)
    lt = []
    for j, t in q.items():
        root = normalize(t).removeprefix("ال").replace("ا", "")
        for p in keys.get(root, ()):
            lt.append([j, p])
    manual = defaultdict(list)
    with MAP.open(encoding="utf8") as f:
        for entry in csv.DictReader(f, delimiter="\t"):
            j = int(entry["quran_number"])
            assert q[j] == entry["quran_title"], (j, q[j])
            name = entry["bab_heading"]
            assert name in names
            for p in names[name]:
                manual[entry["confidence"]].append([j, p])
    return dict(literal=lt, manual=manual["certain"], uncertain=manual["uncertain"])


def evidence(h, text):
    p, e, g, i, n = h
    z = dict(
        start=p,
        end=e,
        unit=g,
        chapter=i,
        name=n,
        paragraphs=e - p,
        words=0,
        four=0,
        counts=Counter(),
        site=defaultdict(list),
    )
    for k in range(p + 1, e + 1):
        w = conjunctions(normalize(text[k - 1])).split()
        z["words"] += len(w)
        z["four"] += max(0, len(w) - 3)
        s = " ".join(reword(w, "word"))
        for a, r in PATTERNS.items():
            num = len(r.findall(s))
            if not num:
                continue
            z["counts"][a] += num
            if a in ("all_khls", "letters_khls", "tawhid", "samad") and p != 1040:
                continue
            z["site"][a].append(k)
    return z


def run(folder, qpath):
    headings, t = heads(folder)
    hs = [evidence(h, t) for h in headings]
    spans = title_set(headings, qpath)
    short = [v for v in hs if v["name"] == "اخلص"]
    byid = Counter((v["unit"], v["chapter"]) for v in hs)
    names = Counter(v["name"] for v in hs if v["name"])
    out = dict(
        detail="Each group starts with an explicit inventory heading. Body and counts exclude the heading, ending before the next or at end of file. Potentially defective numbering, gaps and embedded texts are retained. Named groups and their words are local inventory units, not a reconstruction of 361 sections. Term counts use regular expressions on the standardized spelling of kull shay. Pairs map Quran chapter to the inventory paragraph of a heading.",
        analytical_scope=dict(
            first=hs[0]["start"],
            last=len(t),
            headings=len(hs),
            named=sum(names.values()),
            labels=len(names),
            titles_repeated={n: m for n, m in names.items() if m > 1},
            chapter_ids_repeated=[[g, i, z] for (g, i), z in byid.items() if z > 1],
            words=sum(v["words"] for v in hs),
            four=sum(v["four"] for v in hs),
            named_words=sum(v["words"] for v in hs if v["name"]),
            one_heading=[v["start"] for v in short],
        ),
        pairs=spans,
        by_term={a: [v["start"] for v in hs if v["counts"][a]] for a in PATTERNS},
        headings=hs,
    )
    print(out["analytical_scope"], spans, short)
    return out


if __name__ == "__main__":
    write(run(*sys.argv[1:3]), sys.argv[3])
