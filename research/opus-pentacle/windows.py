"""Regenerate 36 masked viewing windows using macOS sips and the public JPEGs."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from random import Random
import subprocess
from struct import pack
from zlib import compress, crc32, decompress

HERE = Path(__file__).resolve().parent
SCANS = {
    "as28": "685a5ef97e84f375ddf74fa094459ded6ec1b70893f053fdbfae281870fd6bde",
    "as35": "ba02a4f441160336ba7aae27913f8ee9f07258868479c2a660c71333ab56a3ec",
    "protection": "836ff3a99c0a3c70864d73750d12d43ac027892e89170efc720cee318923c7e0",
}


def assignments():
    with (HERE / "frames.csv").open(encoding="utf8", newline="") as f:
        areas = list(csv.DictReader(f))
    rng = Random(81311420)
    for label, scan in (("A", "as35"), ("B", "as35"), ("C", "protection"), ("D", "protection"),
                        ("E", "as28"), ("F", "as28")):
        batch = [q for q in areas if q["plate"] == scan]
        if len(batch) != 6 or len({q["region"] for q in batch}) != 6:
            raise ValueError(scan)
        rng.shuffle(batch)
        for i, q in enumerate(batch, 1):
            yield dict(session=label, order=i, id=f"{rng.getrandbits(36):09x}", **q)


def profile_chunk(raw):
    """Normalise only the creation time of the temporary generic grey profile."""
    label, method, payload = raw.partition(b"\0\0")
    if not method:
        raise ValueError("Unsupported profile")
    profile = decompress(payload)
    if profile[16:20] != b"GRAY" or profile[84:100] != bytes(16):
        raise ValueError("Unexpected colour profile")
    timestamp = pack(">6H", 2000, 1, 1, 0, 0, 0)
    clean = profile[:24] + timestamp + profile[36:]
    data = b"iCCP" + label + method + compress(clean)
    return pack(">I", len(data) - 4) + data + pack(">I", crc32(data))


def remove_labels(path):
    """Drop time stamps and source labels from PNGs without decoding or resampling pixels."""
    data = path.read_bytes()
    signature = b"\x89PNG\r\n\x1a\n"
    if data[:8] != signature:
        raise ValueError("PNG signature")
    safe = [signature]
    pos = 8
    while pos < len(data):
        size = int.from_bytes(data[pos:pos + 4], "big")
        stop = pos + size + 12
        name = data[pos + 4:pos + 8]
        if stop > len(data) or crc32(data[pos + 4:stop - 4]) != int.from_bytes(data[stop - 4:stop], "big"):
            raise ValueError("Bad PNG chunk")
        if name == b"iCCP":
            safe.append(profile_chunk(data[pos + 8:stop - 4]))
        elif name not in (b"eXIf", b"tEXt", b"iTXt", b"zTXt", b"tIME"):
            safe.append(data[pos:stop])
        pos = stop
    if safe[-1][4:8] != b"IEND":
        raise ValueError("Missing PNG end")
    path.write_bytes(b"".join(safe))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scans", type=Path)
    p.add_argument("output", type=Path, help="new directory for six packets")
    args = p.parse_args()
    for scan, digest in SCANS.items():
        if sha256((args.scans / (scan + ".jpg")).read_bytes()).hexdigest() != digest:
            raise SystemExit("Wrong scan " + scan)
    rows = list(assignments())
    if len({q["id"] for q in rows}) != len(rows):
        raise ValueError("duplicate ID")
    args.output.mkdir(parents=True, exist_ok=False)
    for session in "ABCDEF":
        batch = args.output / session
        batch.mkdir()
        names = []
        for q in rows:
            if q["session"] != session:
                continue
            source = args.scans / (q["plate"] + ".jpg")
            detail = batch / (q["id"] + ".png")
            subprocess.run(["sips", "--cropToHeightWidth", q["h"], q["w"],
                            "--cropOffset", q["y"], q["x"], source,
                            "--out", detail, "-s", "format", "png"],
                           check=True, stdout=subprocess.DEVNULL)
            if q["plate"] in {"as35", "as28"}:
                width = 2 * int(q["w"])
                subprocess.run(["sips", "--resampleWidth", str(width), detail],
                               check=True, stdout=subprocess.DEVNULL)
            remove_labels(detail)
            q["sha256"] = sha256(detail.read_bytes()).hexdigest()
            names.append(detail.name)
        prompt = (HERE / "instruction.txt").read_text(encoding="utf8").rstrip()
        (args.output / (session + ".txt")).write_text(
            "\n".join([prompt, *names, ""]), encoding="utf8"
        )
    with (args.output / "views.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
