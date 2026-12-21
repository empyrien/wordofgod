"""Check inventory revisions without changing a score or reopening any withheld item."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import tarfile

from sun import HERE, W, A, T, noun, toggle
from sources import inv

REC = re.compile(r"(?:BH|AB|BB)[0-9]{5}")


def safe(folder, spec, name):
    data = (folder / name).read_bytes()
    assert sha256(data).hexdigest() == spec["sha256"][name]
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as ar:
        for entry in ar:
            s = Path(entry.name).name
            if entry.isfile():
                yield s, entry, ar


def catalogue(folder, spec):
    files = {
        name: ar.extractfile(entry).read()
        for name, entry, ar in safe(folder, spec, "metadata.tar")
        if name.endswith(".csv") or name == "withheld-original-ids.json"
    }
    excluded = set(json.loads(files["withheld-original-ids.json"]))
    rows = {}
    raw = next(v for name, v in files.items() if name.endswith(".csv"))
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")):
        key = row["PIN"].strip()
        if not REC.fullmatch(key) or key in excluded:
            continue
        if not any(
            row[c].replace(",", "").strip() for c in ("Publications", "Manuscripts")
        ):
            continue
        assert key not in rows
        rows[key] = row
    return rows, excluded


def hashes(folder, spec, rows, avoid):
    out = {}
    for name in spec["sha256"]:
        if not name.startswith("original-"):
            continue
        for file, entry, ar in safe(folder, spec, name):
            k = file.removesuffix(".txt")
            if k in rows and k not in avoid:
                assert k not in out
                out[k] = sha256(ar.extractfile(entry).read()).hexdigest()
    return out


def added_trials(new, rows, selected):
    if not selected:
        return {"additional": 0, "wisdom": [], "letter": []}
    words = Counter()
    trials = []
    wisdom = []
    for name in UPDATED["sha256"]:
        if not name.startswith("original-"):
            continue
        for file, entry, ar in safe(new, UPDATED, name):
            k = file.removesuffix(".txt")
            if not k.startswith("BH") or k not in rows:
                continue
            ps = [
                inv.normalize(s).split()
                for s in inv.paragraphs(ar.extractfile(entry).read())
            ]
            vocab = set(t for w in ps for t in w)
            words.update(vocab)
            if k not in selected:
                continue
            seen = False
            for n, w in enumerate(ps, 1):
                for i in range(len(w) - 4):
                    a, m, x, join, y = w[i : i + 5]
                    if join != "و":
                        continue
                    if not seen and x == W:
                        wisdom.append([k, n, i + 3, a, T if a == A else A, y])
                        seen = True
                    if noun(a) and noun(x) and len(m) >= 3 and (g := toggle(a, m)):
                        trials.append([k, n, i + 1, g, y, int(g in vocab)])
    return dict(
        additional=len(selected),
        wisdom=wisdom,
        letter=[v[:-1] for v in trials if words[v[3]] > v[-1] and len(v[3]) >= 5],
    )


UPDATED = json.loads((HERE / "new-inventory.json").read_bytes())
FOCUS = {
    "BB00047",
    "BH09507",
    "BH00948",
    "BH00113",
    "BH02532",
    "BH03368",
    "BH00154",
    "BH05577",
    "BH00884",
    "BH00849",
    "BH08445",
}


def contents(folder, spec, modified):
    old = {}
    for file in spec["sha256"]:
        if file.startswith("original-"):
            for name, entry, ar in safe(folder, spec, file):
                k = name.removesuffix(".txt")
                if k in modified:
                    ps = [
                        inv.normalize(s).split()
                        for s in inv.paragraphs(ar.extractfile(entry).read())
                    ]
                    old[k] = [
                        (w, n, i)
                        for n, row in enumerate(ps, 1)
                        for i, w in enumerate(row, 1)
                    ]
    return old


def alignment(old, new, modified):
    a, b = contents(old, inv.SNAPSHOT, modified), contents(new, UPDATED, modified)
    info = {}
    for k in sorted(modified):
        info[k] = dict(
            old_words=len(a[k]),
            new_words=len(b[k]),
            same_words=[w[0] for w in a[k]] == [w[0] for w in b[k]],
            same_locations=a[k] == b[k],
        )
        if not info[k]["same_words"]:
            continue
        remap = {}
        for i, (old_word, new_word) in enumerate(zip(a[k], b[k], strict=True)):
            if i == 0 or old_word[2] == 1 or new_word[2] == 1:
                if old_word != new_word:
                    remap[f"{old_word[1]}.{old_word[2]}"] = (
                        f"{new_word[1]}.{new_word[2]}"
                    )
        info[k]["moved_starts"] = remap
    return info


def compare(old, new, out):
    a, blocked1 = catalogue(old, inv.SNAPSHOT)
    b, blocked2 = catalogue(new, UPDATED)
    aa = hashes(old, inv.SNAPSHOT, a, blocked2)
    bb = hashes(new, UPDATED, b, blocked1)
    keys = set(aa) & set(bb)
    modified = {k for k in keys if aa[k] != bb[k]}
    known = set(FOCUS)
    with (HERE / "wisdom.csv").open(encoding="utf8") as f:
        known.update(
            r["id"]
            for r in csv.DictReader(f)
            if r["panel"] == "BH" and r["cue2"] == "1"
        )
    referenced = set()
    for path in HERE.glob("*.csv"):
        referenced.update(REC.findall(path.read_text(encoding="utf8")))
    baseline = {"BB": 651, "BH": 11661, "AB": 10902}
    assert len(known) >= 18 and known <= keys
    changes = {
        k: sorted(
            col for col in set(a[k]) | set(b[k]) if a[k].get(col) != b[k].get(col)
        )
        for k in keys
        if a[k] != b[k]
    }
    changes = {k: v for k, v in changes.items() if v}
    labels = [k for k, v in changes.items() if "Date" in v]
    added = {k for k in set(bb) - set(aa) if k.startswith("BH")}
    moved = alignment(old, new, modified)
    newly_available = {
        k
        for k in modified
        if not moved[k]["old_words"] and moved[k]["new_words"] and k.startswith("BH")
    }
    results = dict(
        alignment=moved,
        additional_ids=len(added),
        formerly_empty=sorted(newly_available),
        original_totals=baseline,
        compared={
            p: dict(
                old=sum(k.startswith(p) for k in aa),
                new=sum(k.startswith(p) for k in bb),
                same_id=sum(k.startswith(p) for k in keys),
                different_bytes=sum(k.startswith(p) for k in modified),
                metadata_changes=sum(k.startswith(p) for k in changes),
            )
            for p in baseline
        },
        referenced=len(referenced),
        missing=len(referenced - keys),
        affected=sorted(modified & referenced),
        focus=sorted(known),
        focus_changes=sorted(modified & known),
        dates_changed=sorted(labels),
        changed_fields=dict(
            sorted(Counter(c for v in changes.values() for c in v).items())
        ),
        affected_metadata={k: changes[k] for k in sorted(changes.keys() & known)},
        new_trials=added_trials(new, b, added | newly_available),
    )
    out.mkdir(exist_ok=True, parents=True)
    (out / "editions.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
    print(str(results)[:1306])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    parser.add_argument("collection", type=Path)
    parser.add_argument("updated", type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    compare(args.collection, args.updated, args.out)
