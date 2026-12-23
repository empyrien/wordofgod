"""Anonymous read-only windows on public manuscript pages and comparison text.

Prepare locally on macOS with pypdf 6.21.4 and pypdfium2 5.13.0.
No thresholding, stroke edits, annotations or deskewing.
"""
import argparse
import csv
from hashlib import sha256
import logging
from pathlib import Path
import random
import subprocess
from tempfile import TemporaryDirectory
from zlib import crc32

import pypdfium2 as pdf
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent


def digest(path):
    with path.open("rb") as f:
        value = sha256()
        for b in iter(lambda:f.read(1 << 20),b""):
            value.update(b)
    return value.hexdigest()


def png_pixels(path):
    # Keep pixel, palette and essential transparency chunks. Drop colour
    # profiles, creation times and other source metadata from packet copies.
    data = path.read_bytes()
    signature = b"\x89PNG\r\n\x1a\n"
    assert data[:8] == signature
    i, blocks = 8,[signature]
    while i < len(data):
        j = i + int.from_bytes(data[i:i+4],"big") + 12
        part = data[i+4:j-4]
        assert j <= len(data) and crc32(part)==int.from_bytes(data[j-4:j],"big")
        if part[:4] in (b"IHDR",b"IDAT",b"PLTE",b"tRNS",b"IEND"):
            blocks.append(data[i:j])
        i=j
    assert blocks[-1][4:8]==b"IEND"
    path.write_bytes(b"".join(blocks))


def window(spec, scans, detail):
    src = scans / spec["file"]
    if digest(src) != spec["sha256"]:
        raise ValueError("Source checksum: "+src.name)
    with TemporaryDirectory() as tmp:
        n = int(spec["pdf_page"])-1
        if spec["method"]=="render":
            page = Path(tmp)/"source.png"
            with pdf.PdfDocument(src) as doc:
                doc[n].render(scale=float(spec["scale"])).to_pil().save(page)
        elif spec["method"]=="embed":
            page = Path(tmp)/"source.jpg"
            obj = PdfReader(src).pages[n].images[0]
            assert obj.name.endswith(".jpg")
            page.write_bytes(obj.data)
        else:
            assert spec["method"]=="jpeg"
            page = src
        subprocess.run(["sips","-s","format","png","-c",spec["h"],spec["w"],
                        "--cropOffset",spec["y"],spec["x"],page,"--out",detail],
                       check=True,stdout=subprocess.DEVNULL)
        multiple = int(spec["enlarge"])
        if multiple>1:
            subprocess.run(["sips","-z",str(int(spec["h"])*multiple),
                            str(int(spec["w"])*multiple),detail,"--out",detail],
                           check=True,stdout=subprocess.DEVNULL)
        png_pixels(detail)


def main(scans,out):
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    with (HERE/"pages.csv").open(encoding="utf8") as f:
        data = list(csv.DictReader(f))
    out.mkdir(parents=True,exist_ok=False)
    rng = random.Random(61528001)
    answer=[]
    for label in "GHIJK":
        chosen=[r for r in data if r["session"]==label]
        assert len(chosen)==3 and len({r["passage"] for r in chosen})==3
        rng.shuffle(chosen)
        batch = out/label
        batch.mkdir()
        prompt=(HERE/"line-instructions.txt").read_text(encoding="utf8").strip()
        lines=[prompt]
        for i,r in enumerate(chosen,1):
            name=f"{rng.getrandbits(36):09x}"
            dest=batch/(name+".png")
            window(r,scans,dest)
            lines.append(dest.name)
            answer.append([label,i,name,r["file"],r["passage"],digest(dest)])
        (out/(label+".txt")).write_text("\n".join(lines)+"\n",encoding="utf8")
    assert len({r[2] for r in answer})==len(answer)==len(data)
    with (out/"line-views.csv").open("w",encoding="utf8",newline="") as f:
        wr=csv.writer(f,lineterminator="\n")
        wr.writerow(["session","order","id","source","passage","sha256"])
        wr.writerows(answer)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scans",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    main(args.scans,args.out)
