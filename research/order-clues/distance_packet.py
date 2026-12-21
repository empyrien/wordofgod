"""Prepare independent, mixed, reproducible sheets for the long reading study."""

from collections import Counter, defaultdict
from pathlib import Path
import sys
from hashlib import sha256
from read_screen import load
from read_streams import family
from distance_cases import cases, digest
from distance_joins import docs
from distance_model import HERE
from stride_controls import key
from number_lookup import write


def choices():
    planned = load(HERE / "distance-windows.json")["chosen"]
    extra = load(HERE / "distance-additions.json")
    chosen = defaultdict(list)
    for s in planned:
        for k, j in [[s["pin"], s["position"]]] if s["ties"] == 1 else extra["total_ties"]:
            chosen[k, j, s["step"]].append("main_" + s["method"])
    for a in extra["sustained"]:
        for k, j in a["locations"]:
            chosen[k, j, a["gap"]].append("absolute_sustained")
    for a in extra["old"].values():
        for k, j in a["peak_locations"]:
            chosen[k, j, 7].append("old")
    return chosen


def hash_text(text):
    return sha256(text.encode()).hexdigest()


def prepare(cache, folder):
    choice = choices()
    need = {k for k, j, d in choice}
    books = {k: w for k, w in docs(cache) if k in need}
    entries = []
    variants = defaultdict(list)

    def add(subject, kind, pin, indices, words, reasons):
        assert len(words) == len(indices) == 45
        text = " | ".join(" ".join(words[j : j + 15]) for j in (0, 15, 30))
        uid = key("read-long", subject, kind)[:8].upper()
        r = dict(
            uid=uid,
            case=subject,
            kind=kind,
            pin=pin,
            group=family(pin) if pin.startswith("B") else None,
            positions=indices,
            digest=digest(words),
            text=text,
            reasons=reasons,
        )
        entries.append(r)
        variants[subject].append(r)

    for (k, j, d), why in choice.items():
        w = books[k]
        subject = f"{k}.{j}.{d}"
        idx = list(range(j, j + 45 * d, d))
        source = [w[i - 1] for i in idx]
        if d != 7:
            add(subject, "adjacent" + str(d), k, idx, source, why)
            continue
        label = (
            "planned"
            if any(m.startswith("main") for m in why)
            else "baseline"
            if "old" in why
            else "supplement"
        )
        add(subject, label, k, idx, source, why)
        for rule in ("permuted", "rotated", "next"):
            if rule == "permuted":
                pos = sorted(idx, key=lambda i: key("distance-review-scramble", subject, i))
            elif rule == "rotated":
                pos = idx[15:] + idx[:15]
            else:
                pos = [i + 45 * d for i in idx]
                if pos[-1] > len(w):
                    continue
            add(subject, rule, k, pos, [w[i - 1] for i in pos], why)
    for q, _, u in cases(cache, HERE / "distance-prose.tsv"):
        if q["length"] != 45 or q["change"] != "intact":
            continue
        src = q["source"]
        pin = src[0] if src else q["id"]
        first = src[1] if src else 1
        add(
            q["id"],
            "ordinary" if src else "authored",
            pin,
            list(range(first, first + 45)),
            list(u),
            [q["language"], q["kind"]],
        )
    assert len(set(q["uid"] for q in entries)) == len(entries)
    # Reading an identical 45-word string in overlapping starts adds no information.
    # Preserve all coordinates while assigning a single blinded rating to each distinct string.
    reps = {}
    for r in entries:
        rep = reps.setdefault(r["digest"], r)
        assert rep["text"] == r["text"]
        r["scored_as"] = rep["uid"]
    bins = [[] for _ in range(4)]
    order = sorted(variants, key=lambda q: (-len(variants[q]), key("page-case", q)))
    for q in order:
        used = set()
        for r in sorted(variants[q], key=lambda v: key("page-shuffle", v["uid"])):
            if r["scored_as"] != r["uid"]:
                continue
            opt = [j for j in range(4) if j not in used]
            j = min(
                opt,
                key=lambda i: (
                    len(bins[i]),
                    sum(s["kind"] == r["kind"] for s in bins[i]),
                    key("page-order", r["uid"], i),
                ),
            )
            used.add(j)
            r["page"] = j + 1
            bins[j].append(r)
    assert sum(map(len, bins)) == len(reps)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, b in enumerate(bins, 1):
        rows = sorted(b, key=lambda z: key("ready-long", z["uid"]))
        assert len(set(r["case"] for r in rows)) == len(rows)
        s = "".join(r["uid"] + "\t" + r["text"] + "\n" for r in rows)
        (folder / f"page{i}.tsv").write_text(s, encoding="utf8")
        pages.append(
            dict(n=len(rows), types=Counter(r["kind"] for r in rows), sha256=hash_text(s))
        )
    write(entries, folder / "key.json")
    return dict(
        pages=pages,
        n=len(entries),
        distinct=len(reps),
        all=Counter(r["kind"] for r in entries),
        note="Every tied start kept. Byte-identical strings sent once each to readers, with multiple coordinates linked to one identifier. The separator after each 15 is a reading aid and says nothing about sentence boundaries. Positions count from one. For distance-A and distance-P these positions are relative to the extracted central 45 words of the independent test example.",
    )


if __name__ == "__main__":
    write(prepare(sys.argv[1], sys.argv[2]), sys.argv[3])
