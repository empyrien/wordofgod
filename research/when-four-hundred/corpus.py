"""Public originals, versions, exposure and coordinates for the four hundred study."""

import csv
from collections import Counter
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
PREVIOUS = "d0e5578da38e0a1c8b703482e411ce5a7d677956"
SEA = RESEARCH / "sea-and-pearls"
DIFF = RESEARCH / "points-and-direction"
sys.path.insert(0, str(RESEARCH / "partial-inventory"))
import inventory as inv  # noqa: E402

OLD = inv.SNAPSHOT
NEW = json.loads((SEA / "new-inventory.json").read_text())
SPECIAL = {"BH00948", "BH09507"}
FIND = re.compile(rb"BH[0-9]{5}")


def write(path, rows, fields=None):
    with path.open("w", newline="", encoding="utf8") as stream:
        out = csv.DictWriter(
            stream, fieldnames=fields or list(rows[0]), lineterminator="\n"
        )
        out.writeheader()
        out.writerows(rows)


def read(path):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def save(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf8",
    )


def ids(data):
    return {s.decode() for s in FIND.findall(data)}


def archive(folder, spec, name):
    raw = (folder / name).read_bytes()
    assert sha256(raw).hexdigest() == spec["sha256"][name]
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as tf:
        for obj in tf:
            if obj.isfile():
                yield Path(obj.name).name, obj, tf


def catalogue(folder, spec):
    files = {
        n: tf.extractfile(e).read()
        for n, e, tf in archive(folder, spec, "metadata.tar")
        if n.endswith(".csv") or n == "withheld-original-ids.json"
    }
    blocked = set(json.loads(files["withheld-original-ids.json"]))
    (table,) = [v for k, v in files.items() if k.endswith(".csv")]
    ok = {}
    for r in csv.DictReader(io.StringIO(table.decode("utf-8-sig"))):
        k = r["PIN"].strip()
        if (
            k not in blocked
            and inv.PIN.fullmatch(k)
            and any(
                r[x].replace(",", "").strip() for x in ("Manuscripts", "Publications")
            )
        ):
            assert k not in ok
            ok[k] = r
    return ok, blocked


def previous_prose(path):
    # Derive this once from the precise parent revision, then retain the list.
    result = subprocess.run(
        [
            "git",
            "grep",
            "-o",
            "-h",
            "-E",
            "BH[0-9]{5}",
            PREVIOUS,
            "--",
            "research/*.md",
            "research/**/*.md",
        ],
        cwd=RESEARCH.parent,
        stdout=subprocess.PIPE,
        check=True,
    )
    words = sorted(ids(result.stdout))
    path.write_text("".join(k + "\n" for k in words), encoding="utf8")
    return len(words)


def manifest():
    known = set()
    for p in (*SEA.glob("*.csv"), *SEA.glob("*.md")):
        known.update(ids(p.read_bytes()))
    prose = set((HERE / "prose-ids.txt").read_text().splitlines())
    new = {
        r["id"]
        for r in read(DIFF / "changed.csv")
        if r["delta"] == "added" and r["id"].startswith("BH")
    }
    ed = json.loads((SEA / "editions.json").read_text())
    assert len(new) == 18 and ed["formerly_empty"] == ["BH03642"]
    new.update(ed["formerly_empty"])
    excluded = {(row[0], row[1]) for row in ed["new_trials"]["wisdom"]}
    assert excluded == {("BH01982", 1)} and not ed["new_trials"]["letter"]
    assert not read(DIFF / "retest.csv") and not read(DIFF / "new-elements.csv")
    return known, prose, new, excluded


def inventory(folder, spec, ok, blocked, prefix, include=None):
    observed = set()
    for name in spec["sha256"]:
        if not name.startswith("original-"):
            continue
        for leaf, e, tf in archive(folder, spec, name):
            k = leaf.removesuffix(".txt")
            if (
                k in blocked
                or k not in ok
                or not k.startswith(prefix)
                or (include is not None and k not in include)
            ):
                continue
            assert k not in observed
            observed.add(k)
            raw = tf.extractfile(e).read()
            ps = {
                n: inv.normalize(s).split()
                for n, s in enumerate(inv.paragraphs(raw), 1)
            }
            yield k, ps


def corpora(base, update, extra=None):
    known, prose, new, excluded = manifest()
    old, a = catalogue(base, OLD)
    later, b = catalogue(update, NEW)
    blocked = a | b
    seen = set()
    for p, spec, ok, prefix, include in (
        (base, OLD, old, "BB", None),
        (update, NEW, later, "BH", new),
        (base, OLD, old, "BH", None),
    ):
        for k, ps in inventory(p, spec, ok, blocked, prefix, include):
            if k in seen or k in SPECIAL:
                continue
            seen.add(k)
            if prefix == "BB":
                group = "BB"
            elif k in new:
                group = "added"
            else:
                group = (
                    "exposed"
                    if k in known
                    else ("recorded" if k in prose else "unlisted")
                )
            yield (
                group,
                k,
                {n: w for n, w in ps.items() if (k, n) not in excluded},
                ok[k].get("Language", ""),
            )
    assert new.issubset(seen)
    if extra:
        yield from extra


def library(folder):
    spec = json.loads((RESEARCH / "alignments/volumes.json").read_text())
    for k, source in spec.items():
        raw = (folder / (k + ".xhtml")).read_bytes()
        assert sha256(raw).hexdigest() == source["sha256"]
        root = ET.fromstring(raw)
        chunks = (p for p in root.iter() if p.tag.split("}")[-1] == "p")
        for n, p in enumerate(chunks, 1):
            yield k, n, inv.normalize("".join(p.itertext())).split()


def position(n, i):
    return f"{n}.{i + 1}"


def sample(coords):
    return Counter(r["group"] for r in coords)


if __name__ == "__main__":
    print("Earlier prose IDs", previous_prose(HERE / "prose-ids.txt"))
