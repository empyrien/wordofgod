"""Check the three-position spelling comparison directly in the official Arabic edition."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "blind"))
from predict import normalize
from analyze import parallels

FIRST_PARAGRAPH = "281762148"


def check(path):
    root = ET.parse(path)
    collection = root.find(".//{*}body")[0][0]
    sections = [s for s in collection if s.get("class") == "xc dd"
                and s.find(f".//{{*}}a[@id='{FIRST_PARAGRAPH}']") is not None]
    if len(sections) != 1:
        raise ValueError("Unable to identify the Long Healing Prayer by its stable paragraph anchor")
    rows = []
    anchors = []
    for paragraph in sections[0].findall(".//{*}p"):
        s = normalize("".join(paragraph.itertext()))
        prefix, refrain, _ = s.partition("انت الكافي")
        if refrain and prefix.startswith("بك يا "):
            names = [name.strip() for name in prefix.split("بك يا ")[1:]]
            if len(names) == 3:
                rows.append((len(rows) + 1, names))
                anchors.append(paragraph.find("{*}a[@class='sf']").get("id"))
    result = parallels(rows)
    for match in result["matches"]:
        match["paragraph_anchors"] = [anchors[match[label]-1] for label in ("first", "second")]
    return dict(collection_sha256=sha256(path.read_bytes()).hexdigest(), **result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(check(args.collection), ensure_ascii=False, indent=2) + "\n")
