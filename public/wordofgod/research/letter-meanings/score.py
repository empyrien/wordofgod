"""Test whether the Báb's letter meanings give Bahá'u'lláh's.

python3 score.py COLLECTION   reads passages.csv, reading-1.tsv and reading-2.tsv
"""
import collections
import csv
import json
import sys
from math import comb
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from extract import plain, paragraphs, records

TRADITION = {
    "ا": "آلاء الله", "ب": "بهجة باق بهاء بون", "ت": "تمام تواب", "ث": "ثواب ثابت", "ج": "جمال جلال جل", "ح": "حلم حق",
    "خ": "خمول خبير", "د": "دين ديان دنو", "ذ": "ذو جلال", "ر": "رؤوف", "ز": "زلازل زين", "س": "سناء سميع",
    "ش": "شاء شاكر", "ص": "صادق", "ض": "ضل ضار", "ط": "طوبي طاهر", "ظ": "ظن ظاهر", "ع": "عالم علم",
    "غ": "غني غياث", "ف": "فرج فالق", "ق": "قرآن قادر", "ك": "كافي", "ل": "لغو لطيف", "م": "ملك مالك مجد",
    "ن": "نوال نور", "و": "ويل واحد", "ه": "هان هاد", "ي": "يد",
}
STOP = set("من ان هو الي علي عند يا ما هذا قد في كل اذ اذا لان بان فان وان لا الا ثم حتي لو كما مع بعد قبل دون عن انه انا بل".split())


def norm(word):
    word = plain(word).replace("ؤ", "و").replace("ئ", "ي").replace("ة", "ه")
    return word.rstrip("ء") or word


def loose(word):
    bare = norm(word)
    if len(bare) > 3 and bare[-1] in "هت":
        bare = bare[:-1]
    out = "".join(c for c in bare if c not in "اويء")
    return out[:3] if len(out) > 1 else norm(word)


def tail(chances, k):
    dist = [1.0]
    for p in chances:
        dist = [(dist[i] if i < len(dist) else 0) * (1 - p) + (dist[i - 1] * p if i else 0) for i in range(len(dist) + 1)]
    return min(1.0, sum(dist[k:]))


def sign(a, b):
    n = a + b
    return sum(comb(n, i) for i in range(a, n + 1)) / 2 ** n if n else 1.0


def holm(ps):
    order, out, worst = sorted(range(len(ps)), key=lambda i: ps[i]), [0] * len(ps), 0
    for rank, i in enumerate(order):
        worst = max(worst, min(1, ps[i] * (len(ps) - rank)))
        out[i] = worst
    return out


def reading(name, passages):
    out, bad = {}, []
    for line in (HERE / name).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = [x.strip() for x in line.split("\t")]
        if len(parts) != 4 or parts[0] not in passages or len(parts[1]) != 1:
            bad.append(line)
            continue
        pid, letter, head, meaning = parts
        letter = plain(letter) or letter
        letter = {"ء": "ا"}.get(letter, letter)
        if " ".join(map(plain, meaning.split())) not in " ".join(map(plain, passages[pid]["passage"].split())):
            bad.append(line)
            continue
        out.setdefault((pid, letter, norm(head)), (head, meaning))
    return out, bad


def load(folder):
    words = collections.Counter()
    before = collections.Counter()
    grams = set()
    for _, _, raw in records(folder, "BH"):
        for para in paragraphs(raw):
            p = [norm(w) for w in para.split()]
            words.update(p)
            before.update(a for a, b in zip(p, p[1:]) if b == "الله" and len(a) > 1)
    for _, _, raw in records(folder, "BB"):
        for para in paragraphs(raw):
            p = [norm(w) for w in para.split()]
            grams.update(tuple(p[i:i + 6]) for i in range(len(p) - 5))
    pool = collections.defaultdict(collections.Counter)
    for w, n in before.items():
        if w[0] in "وفبلك" and len(w) > 2 and words[w[1:]] > words[w]:
            w = w[1:]
        if w not in STOP and words["ال" + w] >= 5:
            pool[w[0]][w] += n
    return pool, grams


def quoted(row, letter, head, grams):
    p = [norm(w) for w in row["passage"].split()]
    marks = [i for i, w in enumerate(p) if head in w]
    return any(tuple(p[i:i + 6]) in grams for m in marks for i in range(max(0, m - 5), m + 1) if i + 6 <= len(p))


def units(keys, passages, author):
    out = collections.defaultdict(list)
    for pid, letter, head in sorted(keys):
        if passages[pid]["author"] == author:
            out[passages[pid]["text"], letter, head].append(pid)
    return dict(out)


def key_of(table, form):
    out = collections.defaultdict(lambda: collections.defaultdict(lambda: [set(), 0]))
    for (text, letter, head), pids in table.items():
        cell = out[letter][form(head)]
        cell[0].add(text)
        cell[1] += len(pids)
    return {l: [w for w, _ in sorted(c.items(), key=lambda x: (-len(x[1][0]), -x[1][1], x[0]))] for l, c in out.items()}


def run(bh, bb, pool, form=norm):
    key = key_of(bb, form)
    trad = {l: [form(w) for w in ws.split()] for l, ws in TRADITION.items()}
    other = [u for u in bh if u[2][0] != u[1]]
    rows, chances = [], []
    for u in sorted(bh):
        _, letter, head = u
        mine = set(key.get(letter, []))
        if head[0] == letter:
            cell = pool[letter]
            chance = sum(n for w, n in cell.items() if form(w) in mine) / max(1, sum(cell.values()))
        else:
            rest = [v for v in other if v != u]
            chance = sum(form(v[2]) in mine for v in rest) / max(1, len(rest))
        chances.append(chance)
        k = len(set(trad.get(letter, [])))
        rows.append({"text": u[0], "letter": letter, "head": head, "initial": int(head[0] == letter), "passages": " ".join(bh[u]),
                     "in_bab_key": int(form(head) in mine), "chance": round(chance, 4),
                     "bab_short": int(form(head) in key.get(letter, [])[:k]), "tradition": int(form(head) in trad.get(letter, []))})
    hits = sum(r["in_bab_key"] for r in rows)
    only_b = sum(r["bab_short"] > r["tradition"] for r in rows)
    only_t = sum(r["bab_short"] < r["tradition"] for r in rows)
    p1, p2 = tail(chances, hits), sign(only_b, only_t)
    a1, a2 = holm([p1, p2])
    need = next((k for k in range(len(chances) + 1) if tail(chances, k) <= .025), None)
    return {"units": len(rows), "texts": len({r["text"] for r in rows}), "hits": hits, "expected": round(sum(chances), 2), "p1": p1,
            "hits_needed_for_.025": need, "bab_short": sum(r["bab_short"] for r in rows), "tradition": sum(r["tradition"] for r in rows),
            "only_bab": only_b, "only_tradition": only_t, "p2": p2, "adjusted": [a1, a2],
            "initial_units": sum(r["initial"] for r in rows), "initial_hits": sum(r["initial"] and r["in_bab_key"] for r in rows)}, rows


def once(table, field):
    seen, out = set(), {}
    for u in sorted(table):
        if field(u) not in seen:
            seen.add(field(u))
            out[u] = table[u]
    return out


def main():
    passages = {r["id"]: r for r in csv.DictReader(open(HERE / "passages.csv", encoding="utf-8"))}
    one, bad1 = reading("reading-1.tsv", passages)
    two, bad2 = reading("reading-2.tsv", passages)
    pool, grams = load(Path(sys.argv[1]))
    result = {"lines": [len(one), len(two)], "rejected": [len(bad1), len(bad2)], "agreed": len(set(one) & set(two)),
              "either": len(set(one) | set(two)), "pool": {l: [len(c), sum(c.values())] for l, c in sorted(pool.items())}}
    tables = {}
    for name, keys in (("agreed", set(one) & set(two)), ("either", set(one) | set(two))):
        bb, bh = units(keys, passages, "BB"), units(keys, passages, "BH")
        kept = {u: v for u, v in bh.items() if not all(quoted(passages[i], u[1], u[2], grams) for i in v)}
        result[name + "_dropped_as_quotation"] = len(bh) - len(kept)
        tables[name] = bb, kept
    bb, bh = tables["agreed"]
    result["bab_units"], result["bab_texts"] = len(bb), len({u[0] for u in bb})
    result["main"], rows = run(bh, bb, pool)
    result["can_decide"] = result["main"]["units"] >= 20 and result["main"]["texts"] >= 10
    result["hit"] = result["can_decide"] and max(result["main"]["adjusted"]) <= .05
    result["one_per_letter_and_head"] = run(once(bh, lambda u: u[1:]), bb, pool)[0]
    result["one_per_text"] = run(once(bh, lambda u: u[0]), bb, pool)[0]
    result["either_reader"] = run(tables["either"][1], tables["either"][0], pool)[0]
    result["loose_match"] = run(bh, bb, pool, loose)[0]
    own = [u for u in bb if any(v[0] != u[0] and v[1:] == u[1:] for v in bb)]
    result["bab_against_his_other_texts"] = {"units": len(bb), "repeated_in_another_text": len(own)}
    with open(HERE / "tested.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(HERE / "bab-key.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["letter", "head", "text", "passages"])
        w.writerows([l, h, t, " ".join(p)] for (t, l, h), p in sorted(bb.items(), key=lambda x: (x[0][1], x[0][2], x[0][0])))
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
