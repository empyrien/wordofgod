"""Build the two control inputs offline from the saved public source pages.
Requires beautifulsoup4, tested with 4.15.0. No network access.
Usage: mixed_sources.py GULISTAN_HTML NOOR_RECORDS OUT
"""

import json
import re
import sys
from hashlib import sha256
from pathlib import Path

from bs4 import BeautifulSoup, Tag


def gulistan(html):
    revision = re.search(r'"wgRevisionId":(\d+)', html).group(1)
    assert revision == "286994"
    soup = BeautifulSoup(html, "html.parser")
    main = soup.select_one(".prp-pages-output")
    for note in main.select("sup.reference, style, link"):
        note.decompose()

    digits = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
    records = []
    story = None

    def clean(text):
        return re.sub(r"\s+", " ", text).strip()

    for element in main.children:
        if not isinstance(element, Tag):
            continue
        anchor = element.select_one("span.HighlightedAnchor")
        if anchor is not None:
            number = int(anchor["id"].rsplit("_", 1)[-1].translate(digits))
            story = {"id": f"gulistan-ch1-{number:02d}", "number": number, "segments": []}
            records.append(story)
            continue
        if story is None:
            continue
        if element.name == "p":
            text = clean(element.get_text())
            if text:
                story["segments"].append({"kind": "prose", "text": text})
        elif element.name == "span" and "poem" in element.get("class", []):
            for row in element.select("tr"):
                hemistichs = [clean(cell.get_text()) for cell in row.select(".beyt")]
                hemistichs = [part for part in hemistichs if part]
                if hemistichs:
                    story["segments"].append(
                        {"kind": "verse", "hemistichs": hemistichs, "text": " ".join(hemistichs)}
                    )
        elif clean(element.get_text()):
            raise ValueError(f"Unexpected content {element.name}: {element.get_text()}")

    assert [r["number"] for r in records] == list(range(1, 42))
    for r in records:
        r["text"] = "\n".join(s["text"] for s in r["segments"])

    return [r["text"] for r in records]


def kashifi(folder):
    out = []
    for n in range(1, 29):
        z = 21501347 + n
        r = json.loads((folder / f"record-{z}.json").read_text())["Data"]
        assert (
            r["Id"] == z
            and r["ByGroupFromNumber"] == r["ByGroupToNumber"] == n
            and r["NoorlibId"] == 1987
        )
        t = BeautifulSoup(r["Brief"], "html.parser")
        assert all(w.name == "p" for w in t.find_all(True))
        x = "\n".join(re.sub(r"\s+", " ", p.get_text()).strip() for p in t.find_all("p"))
        assert x and not x.endswith(("...", "…"))
        out.append(x)
    return out


def run(page, noor, o):
    o.mkdir(exist_ok=True, parents=True)
    for name, data in [
        ("gulistan-ch1.txt", gulistan(page.read_text())),
        ("kashifi-q12-1-28.txt", kashifi(noor)),
    ]:
        body = ("\n\n".join(data) + "\n").encode()
        print(name, len(data), len(body.decode().split()), sha256(body).hexdigest())
        (o / name).write_bytes(body)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
