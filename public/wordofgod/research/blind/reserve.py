"""Select the held-out Ḥaydar-‘Alí passage in the published date-added order."""

import argparse
from hashlib import sha256
import html
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from predict import normalize


def select(directory):
    cue = "حيدر قبل علي"
    documents = {}
    sources = {}
    for name in ("gems-divine-mysteries", "days-remembrance", "additional-tablets-bahaullah"):
        data = (directory / (name + ".xhtml")).read_bytes()
        sources[name] = sha256(data).hexdigest()
        documents[name] = ET.fromstring(data)
    counts = {}
    for name, root in documents.items():
        counts[name] = sum(cue in normalize("".join(p.itertext())) for p in root.findall(".//{*}p"))
    if counts["gems-divine-mysteries"] or counts["days-remembrance"]:
        raise ValueError("An earlier reserve book now supplies a candidate")
    data = (directory / "date-added.html").read_bytes()
    sources["date-added"] = sha256(data).hexdigest()
    rows = re.findall(r'<tr id="(\d{9})" class="document-row"[^>]*?data-read-online="([^"]*)"',
                      data.decode("utf-8"))
    entries = [(i, rid, normalize(html.unescape(title)).replace(" ", "")[:44])
               for i, (rid, title) in enumerate(rows, 1)]
    source = documents["additional-tablets-bahaullah"].find("{*}body")[0][0]
    tablets = [section for section in source if section.get("class") == "xc dd"]
    if len(tablets) != len(entries) or not entries:
        raise ValueError("Collection and date-added catalogue disagree")
    candidates = []
    for tablet in tablets:
        paragraphs = tablet.findall(".//{*}p")
        matches = [p for p in paragraphs if cue in normalize("".join(p.itertext()))]
        if not matches:
            continue
        start = normalize(" ".join("".join(p.itertext()) for p in paragraphs)).replace(" ", "")[:700]
        possible = [(i, rid) for i, rid, title in entries if title and title in start]
        if len(possible) != 1:
            raise ValueError("The published incipit must uniquely identify each matching tablet")
        rank, identifier = possible[0]
        for paragraph in matches:
            anchor = next(a.get("id") for a in paragraph if a.get("class") == "sf")
            candidates.append(dict(catalogue_rank=rank, tablet=identifier, anchor=anchor))
    candidates.sort(key=lambda item: item["catalogue_rank"])
    return {"source_sha256": sources, "catalogue_size": len(rows), "cue": cue,
            "matched_paragraphs": counts, "ordered_candidates": candidates,
            "prediction": "Ḥájí Mírzá Ḥaydar-‘Alí of Iṣfahán", "first": candidates[0]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(select(args.sources), ensure_ascii=False, indent=2) + "\n")
