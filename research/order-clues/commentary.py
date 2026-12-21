"""Make a separate local dictionary of cited public texts by ‘Abdu’l-Bahá."""

import csv, io, json, re, sys
from collections import Counter
from pathlib import Path
from stage import normalize, paragraphs
from inventory import contents, SNAPSHOT


def ab_catalog(folder):
    files = dict(contents(folder, "metadata.tar"))
    exclude = set(json.loads(files["withheld-original-ids.json"]))
    data = next(v for k, v in files.items() if k.endswith(".csv"))
    out = {}
    for row in csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")):
        k = row["PIN"].strip()
        if not re.fullmatch("AB[0-9]{5}", k) or k in exclude:
            continue
        if not any(row[f].replace(",", "").strip() for f in ("Manuscripts", "Publications")):
            continue
        if k in out:
            raise ValueError(k)
        out[k] = row
    return out


def make(folder):
    rows = ab_catalog(folder)
    seen = set()
    for archive in SNAPSHOT["sha256"]:
        if not archive.startswith("original-"):
            continue
        for name, raw in contents(folder, archive):
            k = name.removesuffix(".txt")
            if k not in rows:
                continue
            if k in seen:
                raise ValueError(k)
            seen.add(k)
            for n, p in enumerate(paragraphs(raw), 1):
                t = normalize(p)
                if t:
                    yield k, n, t


if __name__ == "__main__":
    by = Counter()
    with open(sys.argv[2], "w", encoding="utf8") as f:
        for k, i, t in make(Path(sys.argv[1])):
            by[k] += len(t.split())
            print(k, i, t, file=f, sep="\t")
    print(len(by), sum(by.values()))
