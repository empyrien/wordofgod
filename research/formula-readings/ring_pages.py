"""Stream local archival thumbnails into a private projection cache, one PDF at a time.
python3 -B ring_pages.py PDF_DIR PRIVATE [jobs] [inba41.pdf ...]
"""

import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from struct import pack

import pypdfium2 as pdf

WIDTH = 320


def build(args):
    file, priv = args
    dest = priv / (file.name + ".gray")
    digest = sha256(file.read_bytes()).hexdigest()
    df = pdf.PdfDocument(file)
    with dest.with_suffix(".part").open("wb") as fp:
        fp.write(pack("<I", len(df)))
        for j in range(len(df)):
            p = df[j]
            width, height = p.get_size()
            bitmap = p.render(scale=(WIDTH - 1e-5) / max(width, height), grayscale=True)
            q = bitmap.to_numpy()
            rows, cols = q.shape[:2]
            assert q.size == rows * cols
            fp.write(pack("<HH", cols, rows))
            fp.write(q.tobytes())
            bitmap.close()
            p.close()
    n = len(df)
    df.close()
    dest.with_suffix(".part").replace(dest)
    return [file.name, n, digest, sha256(dest.read_bytes()).hexdigest()]


def main(base, priv, jobs=1, chosen=()):
    priv.mkdir(exist_ok=True, parents=True)
    names = [base / s for s in chosen] if chosen else sorted(base.glob("inba*.pdf"))
    names.sort(key=lambda s: s.name != "inba41.pdf")
    with ProcessPoolExecutor(max_workers=jobs) as pool, (priv / "render.csv").open("w") as fp:
        sw = csv.writer(fp, lineterminator="\n")
        sw.writerow(["input", "pages", "sha256", "cache"])
        for r in pool.map(build, [(name, priv) for name in names]):
            sw.writerow(r)
            fp.flush()
            print(*r[:2], flush=True)


if __name__ == "__main__":
    main(
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        int(sys.argv[3]) if len(sys.argv) > 3 else 1,
        sys.argv[4:],
    )
