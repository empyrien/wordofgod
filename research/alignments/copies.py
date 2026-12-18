"""Collate assigned responses by sense unit. Manual readings and source images
stay separate. Optional --images verifies the PDF and print fingerprints.
Usage: python copies.py OUTPUT SCANS LEGACY [--fetch] [--images]
"""

from pathlib import Path
from hashlib import sha256
from html import unescape
from itertools import combinations
from zipfile import ZipFile
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

from sentences import HERE, normalize, save, stable
from materials import load
from turns import exceptions, predict
from refrains import POEM

LIB = "https://www.datocms-assets.com/74307/"
TYPED = {
    "INBA15": (
        "1662926615-inba_typed_015.docx",
        "8b3c42f754e0fdaa52a35a705aa93997e63b9ada72f10b56d99027281443693d",
    ),
    "INBA19": (
        "1662926620-inba_typed_019_proofed.docx",
        "e4e78734f80ed02900bb7e9768c6ef5818262b6c2afec2e0952167c585c93d04",
    ),
    "INBA26": (
        "1662926644-inba_typed_026_proofed.docx",
        "94d7f91327adfd1fdaa83152c0ebae3c0b144ad300e5cac88c2c167a74d7daca",
    ),
    "INBA32": (
        "1662926649-inba_typed_032.docx",
        "d7f98904e68735904dc39f7bdd00e7f0e70412b7264cc408803dac5d6848065c",
    ),
    "INBA36": (
        "1662926654-inba_typed_036.docx",
        "f2b05d0f2a0c4f2812d2ddc7526e0ad03b90a58fa417551e8d437d19a9e5ca8c",
    ),
    "INBA81": (
        "1662999636-inba_typed-bwc-081.doc",
        "9addc8552decfd2f3d9575531ff75b4ae777f9b932f1d73bc0a0ab32e9b4972b",
    ),
}
OOL = (
    "https://oceanoflights.org/bahaullah-st-100-ar/",
    "5663d188e0930748b8b34f324c0102926baa689bfd5ec7a5f4401ccb3a7fceb0",
)
COLS = [
    j
    for i in range(1, 48)
    for j in (["13", "13x"] if i == 13 else ["36a", "36"] if i == 36 else [str(i)])
]


def file(path, url, expect, fetch):
    if fetch and not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        data = subprocess.check_output(["curl", "-fsSL", "--max-time", "180", url])
        if sha256(data).hexdigest() != expect:
            raise ValueError("Changed file. Inspect before use " + url)
        with path.open("xb") as f:
            f.write(data)
    if sha256(path.read_bytes()).hexdigest() != expect:
        raise ValueError(str(path))
    return path


def images(path, sources, fetch):
    for k, row in sources.items():
        if k == "GSH":
            for p, h in zip(row["starts"], row["digest"], strict=True):
                file(path / f"gs-{p}.gif", row["id"] + p + ".gif", h, fetch)
        else:
            file(
                path / ("v0" + k[-2:] + ".pdf"),
                LIB + row["id"] + ".pdf",
                row["digest"],
                fetch,
            )


def doc(p):
    if p.suffix == ".doc":
        return subprocess.check_output(
            ["textutil", "-convert", "txt", "-stdout", p]
        ).decode("utf-8")
    with ZipFile(p) as z:
        t = ET.fromstring(z.read("word/document.xml"))
    return "\n".join(
        "".join(n.text or "" for n in b.findall(".//{*}t"))
        for b in t.findall(".//{*}p")
    )


def transcriptions(path, legacy, fetch):
    out = {}
    for k, (name, h) in TYPED.items():
        p = file(path / ("typed0" + k[-2:] + Path(name).suffix), LIB + name, h, fetch)
        s = normalize(doc(p))
        i = s.index("يا حرف البقا فالبس")
        assert s.count("يا حرف البقا فالبس") == 1
        e = s.index("التي لا", i + 2495)
        # Limit the count to the closing response.
        end = s.index("سبحان", e) + len("سبحان")
        t = s[i:end]
        a = t.index("برقع")
        b = t.index("النهار", a)
        reply = t[t.index("الست", a) : b].split("بلي ثم بلي")
        out[k] = dict(
            prefix_count=t.count("سبحان"),
            at25=t[a:].split("عن ", 1)[1].split()[0],
            at42=t[b:].split("من ", 1)[1].split()[0],
            twice=len(reply) - 1,
            after_question=reply[0].count("سبحان"),
            text_to_final_prefix=stable(t),
        )
    s = file(legacy / "ool.html", *OOL, fetch).read_text()
    s = s[s.index('<div class="tablet-content') :]
    t = normalize(unescape(re.sub(r"<.*?>", " ", s.split("</div>")[0], flags=re.S)))
    t = t[t.index("يا حرف") :]
    chunks = t.split("سبحان")[1:]
    by_word = {"من": "A", "خلق": "A", "ربي": "B", "رب": "B"}
    seq = "".join(by_word[a.split()[0]] for a in chunks)
    out["GSH"] = dict(
        prefix_count=len(seq),
        typed_sequence=seq,
        at25=t.split("برقع", 1)[1].split("عن ", 1)[1].split()[0],
        at42=t.split("النهار", 1)[1].split("من ", 1)[1].split()[0],
        twice=t.count("بلي ثم بلي"),
        text=stable(t),
    )
    return out


def align(seq, breaks):
    keep = set(map(str, range(1, 48)))
    for w in breaks.split():
        if w.startswith("-"):
            keep.remove(w[1:])
        else:
            assert w in COLS and w not in keep
            keep.add(w)
    assert len(keep) == len(seq)
    it = iter(seq)
    row = {k: next(it) if k in keep else "-" for k in COLS}
    assert "".join(x for x in row.values() if x != "-") == seq
    return row


def analyze(seq, breaks):
    row = align(seq, breaks)
    loc = [k for k in row if row[k] != "-"]
    steps = exceptions(seq)
    standard = "".join(predict(47, (25, 27, 42)))
    return dict(
        sequence=seq,
        n=len(seq),
        A=seq.count("A"),
        B=seq.count("B"),
        repeats=steps,
        repeat_locations=[loc[i - 1] for i in steps],
        at_25=row["24"] + row["25"],
        at_27=row["26"] + row["27"],
        at_42=row["41"] + row["42"],
        at_38=row["38"],
        exact=seq == standard,
        shared_locations=sum(x != "-" for x in row.values())
        - sum(row[k] != "-" for k in ("36a", "13x")),
        same_at_location=sum(row[str(i)] == v for i, v in enumerate(standard, 1)),
        aligned=row,
    )


def run(dest, path, legacy, fetch=False, scan=False):
    src = load(HERE / "readings.json")
    if scan:
        images(path, src, fetch)
    typed = transcriptions(path, legacy, fetch)
    modern = load(dest / "refrains.json")["sources"]
    rows = {s: analyze(r["examples"][POEM]["sequence"], "") for s, r in modern.items()}
    for s, r in src.items():
        seq = "".join(r["starts"].values())
        rows[s] = analyze(seq, r["breaks"])
    pred = "".join(predict(47, (13, 15, 24, 26, 41)))
    same = []
    for a, b in combinations(rows, 2):
        if rows[a]["aligned"] == rows[b]["aligned"]:
            same.append([a, b])
    columns = {i: "".join(v["aligned"][i] for v in rows.values()) for i in COLS}
    return dict(
        typed=typed,
        rows=rows,
        same=same,
        unanimous=[i for i, v in columns.items() if len(set(v)) == 1],
        stable_end=[i for i, v in columns.items() if "-" not in v],
        forecast32=dict(
            pred=pred,
            exact=pred == rows["INBA32"]["sequence"],
            aligned19=rows["INBA19"]["aligned"] == rows["INBA32"]["aligned"],
        ),
    )


if __name__ == "__main__":
    dest, path, legacy = map(Path, sys.argv[1:4])
    data = run(dest, path, legacy, "--fetch" in sys.argv, "--images" in sys.argv)
    save(dest / "copies.json", data)
