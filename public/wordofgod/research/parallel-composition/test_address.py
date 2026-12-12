"""Test the frozen address rule. Standard library, Python 3.10+."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "partial-inventory"))
from inventory import records, paragraphs, normalize, link

def first(words):
    return next((i for i, w in enumerate(words) if len(w) >= 5 and w.startswith("ال")), None)

def extract(pin, raw, counts):
    w = normalize(" ".join(paragraphs(raw))).split()
    counts["records"] += 1
    if "يا" not in w[:14]:
        return
    i = w.index("يا")
    if len(w) < i + 35:
        return
    j = i + (3 if w[i + 2] in ("قبل", "بعد") else 1)
    label = w[j].removeprefix("عبد").removeprefix("ال")
    if len(label) < 3:
        return
    words = w[j + 1 + (w[j + 1] == "ان"):]
    if words[0] in ("استمع", "اسمع") and words[1] == "نداء":
        frame = words[1]
    elif words[0] == "عليك" and words[1] in ("سلام", "بهاء"):
        frame = words[1]
    elif words[0] in ("يذكرك", "ذكرك", "يناديك"):
        frame = words[0]
    elif words[:2] == ["قد", "اتي"]:
        frame = words[1]
    else:
        return
    counts["frame"] += 1
    k = first(words[:8])
    if k is None:
        counts["no_target"] += 1
        return
    later = first(words[8:30])
    x = words[k][2:]
    return dict(pin=pin, label=label, frame=frame, prefix=" ".join(words[:k]),
                target=x, later="" if later is None else words[8 + later][2:],
                match="repeat" if label == x else "ending" if echo(label,x) else "miss",
                opening=" ".join(w[i:j+1] + (["ان"] if w[j+1] == "ان" else []) + words[:k+1]),
                url=link(pin))

def echo(label, target):
    return label != target and label[-2:] == target[-2:]

def score(rows, group="frame", target="target", n=19999):
    rng = random.Random(71203)
    groups = defaultdict(list)
    for r in rows:
        groups[r[group]].append(r)
    totals = [0] * n
    expected = 0.
    observed = 0
    for batch in groups.values():
        labels = [r["label"] for r in batch]
        matrix = [[int(echo(x, r[target])) for x in labels] for r in batch]
        observed += sum(a[j] for j,a in enumerate(matrix))
        expected += sum(map(sum,matrix)) / len(batch)
        if not n:
            continue
        ix = list(range(len(batch)))
        for trial in range(n):
            rng.shuffle(ix)
            totals[trial] += sum(a[b] for a,b in zip(matrix, ix))
    tail = (1 + sum(x >= observed for x in totals)) / (n+1) if n else None
    return dict(N=len(rows), hits=observed, expected=round(expected,4), p=tail)

def mode(rows):
    counts = Counter(r["target"] for r in rows)
    return min(counts, key=lambda x:(-counts[x],x), default="")

def predictions(train, r):
    x = r["label"]
    same = [a for a in train if a["frame"] == r["frame"]]
    out = dict(formula=mode(same))
    for prefix, pool in [("",train), ("within_",same)]:
        out[prefix+"name"] = mode(a for a in pool if a["label"] == x)
        out[prefix+"ending"] = mode(a for a in pool if a["label"] != x and a["label"][-2:]==x[-2:])
    return out

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("split", choices=["train","test"])
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    part = defaultdict(list)
    counts = defaultdict(Counter)
    for pin, _, raw in records(args.collection, "BH"):
        split = "train" if pin[-1] in "0123456" else "test"
        if split == "test" and args.split == "train":
            continue
        row = extract(pin, raw, counts[split])
        if row:
            part[split].append(row)
    rows = sorted(part[args.split], key=lambda r:r["pin"])
    print(args.split, counts[args.split], Counter(r["match"] for r in rows))
    pairs = {(r["label"],r["target"]) for r in rows if r["match"] == "ending"}
    print("primary",score(rows),"distinct pairs",len(pairs))
    print("exact prefix",score(rows,group="prefix"))
    unique = {}
    for r in rows:
        unique.setdefault(r["label"],r)
    print("one per label",score(list(unique.values())))
    both = [r for r in rows if r["later"]]
    for field in ("target","later"):
        print("paired",field,score(both,target=field,n=0))
    for f in sorted({r["frame"] for r in rows}):
        print(f,score([r for r in rows if r["frame"]==f],n=0))
    if args.split == "test":
        train = part["train"]
        old = {a["label"] for a in train}
        print("unseen labels",score([r for r in rows if r["label"] not in old]))
        print("new pairs",sorted(pairs-{(a["label"],a["target"]) for a in train}))
        for r in rows:
            r.update(predictions(train,r))
        for left,right in [("name","formula"),("name","ending"),("within_name","within_ending")]:
            shared = [r for r in rows if r[left] and r[right]]
            print("shared",len(shared),{key:sum(r[key]==r["target"] for r in shared) for key in [left,right]})
    if args.csv and rows:
        with args.csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

if __name__ == "__main__":
    main()
