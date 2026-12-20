"""Count differences isolated in unique literal surroundings. See editions-plan.md."""

from array import array
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
import json
import re
import unicodedata
import xml.etree.ElementTree as ET

from corpus import (
    RESEARCH,
    archive,
    manifest,
    inv,
    NEW,
    OLD,
    catalogue,
    inventory,
    write,
    save,
)
from five import flat
from freeze import args
from parallel import insertion
from measure import A, T, number

KEEP = {
    f"BH{i:05d}"
    for i in (
        94,
        133,
        263,
        425,
        507,
        810,
        3598,
        3914,
        540,
        600,
        798,
        948,
        1196,
        1479,
        1765,
        1847,
        2103,
        3757,
        3838,
        4053,
        4280,
        4842,
        4856,
        5033,
        5884,
        7246,
        8352,
        9187,
        9507,
        10312,
    )
}
TWIN = {A, T}


def sequence(w):
    return sha256(" ".join(w).encode()).hexdigest()


def versions(base, update):
    previous, b = catalogue(base, OLD)
    current, c = catalogue(update, NEW)
    new = manifest()[2]
    groups = []
    snapshots = {}
    for folder, spec, cat, keys, tag in [
        (base, OLD, previous, None, "old"),
        (update, NEW, current, new | KEEP, "new"),
    ]:
        for k, ps in inventory(folder, spec, cat, b | c, "BH", keys):
            w = [t for line in ps.values() for t in line]
            if k in KEEP | new:
                snapshots.setdefault(k, {})[tag] = dict(
                    tokens=len(w),
                    words=sequence(w),
                    paragraphs=sequence([" ".join(q) + "\n" for q in ps.values()]),
                )
            if (tag == "new") == (k in new):
                groups.append((k, ps))
    assert len({k for k, _ in groups}) == len(groups)
    tags = {k: (current if k in new else previous)[k]["Recipient"] for k, ps in groups}
    known = tags["BH00425"]
    assert tags["BH01847"] == known
    recipients = {}
    for name, who in [
        ("individual", lambda t: t == known),
        ("including_others", lambda t: known in t),
        ("all", lambda t: True),
    ]:
        count = Counter()
        ids = []
        for k, ps in groups:
            if not who(tags[k]):
                continue
            count["works"] += 1
            w, _ = flat(ps)
            count["words"] += len(w)
            for term in (A, T):
                count[term] += w.count(term)
                count["works." + term] += int(term in w)
            count["both"] += int(T in w and A in w)
            if name != "all" and T in w:
                ids.append(k)
        recipients[name] = {"counts": dict(count), "examples": sorted(ids)}
    digits = []
    for filename in OLD["sha256"]:
        if not filename.startswith("original-"):
            continue
        for leaf, e, tf in archive(base, OLD, filename):
            k = leaf.removesuffix(".txt")
            if not k.startswith("BB") or k not in previous or k in b | c:
                continue
            for n, p in enumerate(inv.paragraphs(tf.extractfile(e).read()), 1):
                if not any(t.isdecimal() for t in p):
                    continue
                raw = "".join(str(unicodedata.decimal(t, t)) for t in p)
                for hit in re.finditer(r"(?<!\d)400(?!\d)", raw):
                    digits.append([k, n, hit.start() + 1])
    return groups, snapshots, recipients, sorted(digits)


def archive_volumes(folder):
    words = []
    anchors = []
    coords = array("I")
    para = array("I")
    books = []
    extracts = {}
    observed = Counter()
    info = json.loads((RESEARCH / "alignments/volumes.json").read_text())
    for tag, row in info.items():
        raw = (folder / (tag + ".xhtml")).read_bytes()
        assert sha256(raw).hexdigest() == row["sha256"]
        if tag == "selections-writings-bab":
            continue
        root = ET.fromstring(raw)
        for n, p in enumerate(root.iterfind(".//{*}p"), 1):
            words_here = inv.normalize("".join(p.itertext())).split()
            anchor = next((x.get("id") for x in p.iter() if x.get("id")), "")
            if anchor in ("239439772", "131533185", "992023215"):
                extracts[anchor] = words_here
            if len(words_here) < 11:
                continue
            ix = len(anchors)
            anchors.append((tag, n, anchor))
            books.append((len(words), len(words_here)))
            for j, t in enumerate(words_here):
                words.append(t)
                coords.append(j)
                para.append(ix)
            observed[tag] += len(words_here) - 10
    return words, anchors, coords, para, books, extracts, observed


def key(x, i):
    return x[i - 5 : i] + x[i + 1 : i + 6]


def align(w, ref):
    flat_w, xy = flat(w)
    m = SequenceMatcher(a=ref, b=flat_w, autojunk=False)
    ops = m.get_opcodes()
    edits = []
    for op, i, j, u, v in ops:
        if op != "equal" and j and i < len(ref):
            edits.append(
                dict(
                    operation=op,
                    library=str(i + 1) + "-" + str(j) if i < j else "—",
                    inventory=xy[u:v],
                    from_library=" ".join(ref[i:j]),
                    from_inventory=" ".join(flat_w[u:v]),
                )
            )
    return dict(
        library_words=len(ref),
        record_words=len(flat_w),
        matched=sum(j - i for op, i, j, u, v in ops if op == "equal"),
        edits=edits,
    )


def spacing(ps):
    out = {}
    for start in (1, 2):
        q = [t for n, row in ps.items() if n >= start for t in row]
        for join in (False, True):
            text = [t for t in q if not (join and t == "و")]
            idx = [i for i, t in enumerate(text) if t == "قد"][:6]
            close = text.index("كذلك", idx[-1])
            out[str(start) + (".attached" if join else ".separate")] = dict(
                lengths=[b - a for a, b in zip(idx, idx[1:] + [close], strict=True)],
                noun_slots=[i + 1 for i, t in enumerate(text[:close]) if t in TWIN],
                # Count spacing only. The lexical spelling of the following term is held fixed.
            )
    return out


def compare(a):
    ref, anchors, within, para, books, extracts, coverage = archive_volumes(a.volumes)
    # A tuple stores the exact ten words. No hashing approximation.
    ref = tuple(ref)
    idx = {}
    for start, size in books:
        for i in range(start + 5, start + size - 5):
            s = key(ref, i)
            idx[s] = i if s not in idx else -1
    duplicates = sum(v < 0 for v in idx.values())
    groups, snapshots, recipients, digits = versions(a.base, a.update)
    mods = {}
    focus = {}
    for k, ps in groups:
        if k == "BH08352":
            focus["five"] = align(
                {n: p for n, p in ps.items() if n != 1}, extracts["131533185"]
            )
            focus["spacing"] = spacing(ps)
        if k == "BH04053":
            focus["prayer"] = align({2: ps[2]}, extracts["239439772"])
        if k == "BH00133":
            focus["alternate"] = align({14: ps[14]}, extracts["992023215"])
        words, coords = flat(ps)
        w = tuple(words)
        for j in range(5, len(w) - 5):
            i = idx.get(key(w, j), -1)
            if i < 0:
                continue
            if i in mods:
                mods[i] = None
                continue
            wide = (
                j >= 15
                and j + 15 < len(w)
                and within[i] >= 15
                and within[i] + 15 < books[para[i]][1]
                and w[j - 15 : j - 5] == ref[i - 15 : i - 5]
                and w[j + 6 : j + 16] == ref[i + 6 : i + 16]
            )
            mods[i] = (k, coords[j], w[j], wide)
    tables = {"5": Counter(), "15": Counter()}
    delta = []
    for i, info in sorted(mods.items()):
        if info is None:
            continue
        k, xy, x, wide = info
        y = ref[i]
        d = number(x, y)
        kind = (
            "same"
            if x == y
            else (
                "lib_add"
                if insertion(x, y)
                else ("lib_drop" if insertion(y, x) else "other")
            )
        )
        label = x in TWIN or y in TWIN
        for n, active in [("5", True), ("15", wide)]:
            if not active:
                continue
            z = tables[n]
            z["sites"] += 1
            z[kind] += 1
            if d in (-400, 400):
                z["delta" + str(d)] += 1
            if label:
                z["noun." + kind] += 1
        if kind != "same" or label:
            book, n, anchor = anchors[para[i]]
            delta.append(
                dict(
                    id=k,
                    pi_position=xy,
                    inventory=x,
                    book=book,
                    paragraph=n,
                    anchor=anchor,
                    offset=within[i] + 1,
                    library=y,
                    delta=d,
                    change=kind,
                    strict=int(wide),
                )
            )
    metadata = dict(
        works=len(groups),
        library_windows=coverage,
        distinct_windows=len(idx),
        nonunique_reference=duplicates,
        nonunique_inventory=sum(x is None for x in mods.values()),
        comparison=tables,
        selected=focus,
        releases=snapshots,
        recipient_diagnostic=recipients,
        bab_raw_400=digits,
    )
    write(a.out / "variants.csv", delta)
    save(a.out / "variants.json", metadata)
    print("Inventory positions", len(groups), "works", tables)
    print("Focal", focus["five"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions.")
    compare(args())
