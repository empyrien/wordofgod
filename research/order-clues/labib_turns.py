"""PI vs printed word divisions before the marked turning point.
pypdf 6.21.4 positions are whitespace counts, not a critical edition.
"""

import re, sys, json
from pathlib import Path
from hashlib import sha256
from pypdf import PdfReader

PAGES = {4: 24, 8: 29, 10: 31, 13: 35}


def heading_to_end(reader, page, letter):
    # Every selected heading starts on one page and continues on the next.
    first = reader.pages[page - 1].extract_text().split("بسم", 1)[1]
    last = reader.pages[page].extract_text().split("بسم")[0]
    allwords = " ".join((first + " " + last).split()[3:])
    if letter == 4:
        x = allwords.split("دونهما")[0] + "دونهما"
    elif letter == 8:
        x = allwords.split("القدّار المتقدّر")[0]
    elif letter == 10:
        x = allwords.split("هوالملک المتين")[0]
        assert x.split()[-3:] == ["لا", "اله", "الاّ"]
        x = " ".join(x.split()[:-3])
    else:
        x = allwords.split("الجود")[0] + "الجود"
    raw = x.split()
    clean = re.sub(r"(?<!\S)و\s+", "و", x).split()
    return dict(
        pages=[page, page + 1],
        last=raw[-5:],
        raw=len(raw),
        joined=len(clean),
        single_waw=raw.count("و"),
    )


if __name__ == "__main__":
    p = Path(sys.argv[1])
    assert (
        sha256(p.read_bytes()).hexdigest()
        == "f9a728ba5504dce3d452ea6778a318cf92f88a01072268c818472e52d4b479ec"
    )
    doc = PdfReader(p)
    data = {k: heading_to_end(doc, v, k) for k, v in PAGES.items()}
    Path(sys.argv[2]).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
