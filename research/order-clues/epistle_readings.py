"""Count the words before al-azal in two printings. pypdf==6.21.4.
The second file consists of page images. Its manual line counts require
human review rather than OCR. The included file hash specifies the image.
"""

from hashlib import sha256
from pathlib import Path
import sys, json
from pypdf import PdfReader


def count(line_counts):
    words = sum(n for n, c in line_counts)
    waw = sum(c for n, c in line_counts)
    return dict(
        before_by_line=line_counts,
        before=words,
        waw=waw,
        first_word=words + 1,
        joined=words - waw + 1,
    )


def main(lab, ganj):
    h, g = [sha256(Path(q).read_bytes()).hexdigest() for q in [lab, ganj]]
    assert h == "f9a728ba5504dce3d452ea6778a318cf92f88a01072268c818472e52d4b479ec"
    assert g == "369c55da3c26daa10393f8a5d13ee126d8b34bc4712a9faa0a6c61d8bccc20aa"
    page = PdfReader(lab).pages[41].extract_text()
    p = page[page.index("انّ هذا") :]
    lines = p[: p.index("الازل")].splitlines()
    rows = [[len(t.split()), t.split().count("و")] for t in lines]
    # Each image row up to but excluding the target. Count detached waw tokens
    # as a second column, including a waw at the end of a line.
    manual = [[21, 0], [22, 1], [24, 2], [22, 2], [21, 3], [25, 4], [18, 0], [23, 2], [6, 0]]
    return dict(
        columns=["space-separated units before target on this line", "of which standalone waw"],
        labib=dict(
            url="https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf",
            page=42,
            sha256=h,
            method="pypdf 6.21.4 words",
            **count(rows),
        ),
        ganj=dict(
            url="http://bluefin.live/wp-content/uploads/2022/07/hushmand_dihqan_ganj-i-pinhan.pdf",
            page=8,
            sha256=g,
            method="manual. Count مادونی as one. Line 9 stops after الثاء.",
            **count(manual),
        ),
    )


if __name__ == "__main__":
    Path(sys.argv[3]).write_text(
        json.dumps(main(sys.argv[1], sys.argv[2]), ensure_ascii=False, indent=2) + "\n",
        encoding="utf8",
    )
