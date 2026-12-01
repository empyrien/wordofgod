"""Render a measured ring and the Aqdas ¶94 grid from the study data using Pillow."""
import argparse
import csv
import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from aqdas.original import paragraphs, words


def draw_figure(aqdas, latin_font, arabic_font):
    bg, ink, soft, rule = "#fcfbf8", "#172f36", "#425960", "#b9c8c6"
    accent, active = "#21675e", "#a94b23"
    image = Image.new("RGB", (1440, 800), bg)
    draw = ImageDraw.Draw(image)
    face = lambda size: ImageFont.truetype(str(latin_font), size)
    arabic = ImageFont.truetype(str(arabic_font), 31)
    def label(x, y, s, size=25, fill=ink, anchor="la"):
        draw.text((x,y), s, font=face(size), fill=fill, anchor=anchor)
    label(60, 40, "The Báb’s circular talisman", 43)
    label(762, 40, "A diagonal in the Kitáb-i-Aqdas", 43)
    label(60, 105, "Cambridge B.6  ·  Third ring", fill=soft)
    label(762, 105, "Paragraph 94  ·  First 81 Arabic letters", fill=soft)
    draw.line((717, 42, 717, 752), fill=rule, width=2)
    cx, cy = 355, 417
    def point(degrees, radius):
        angle = math.radians(degrees)
        return cx + radius*math.sin(angle), cy - radius*math.cos(angle)
    with (HERE/"circle"/"sectors.csv").open() as f:
        sectors = list(csv.DictReader(f))
    for radius in (194, 146):
        draw.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), outline=accent, width=3)
    for sector in sectors:
        a = float(sector["clockwise_start_degrees"])
        b = float(sector["clockwise_width_degrees"])
        draw.line((point(a,146),point(a,194)), fill=accent, width=2)
        x,y = point(a+b/2,170)
        draw.ellipse((x-7,y-7,x+7,y+7), fill=accent)
    label(cx, cy-11, "19 sectors", 35, accent, "mm")
    label(cx, cy+31, "one sign in each", 24, soft, "mm")
    label(60, 670, "Divider angles come from the scan.", 25)
    label(60, 711, "Each dot represents one observed sign.", 25)
    row = next(r for r in json.loads((HERE/"grids.json").read_text())["results"]
               if r["source"]=="Aqdas" and r["size"]==9)
    hit = next(h for h in row["target_hits"] if h["unit"]==94 and h["term"]=="بهاء")
    grid = "".join(words(paragraphs(aqdas)[93]))[:81]
    selected = hit["cells_1based"]
    assert "".join(grid[i-1] for i in selected) == hit["term"]
    cell, left, top = 50, 876, 184
    for i,ch in enumerate(grid):
        r,col = divmod(i,9)
        x,y=left+(8-col)*cell,top+r*cell
        chosen = i+1 in selected
        draw.rectangle((x,y,x+cell,y+cell), fill=active if chosen else bg, outline=rule, width=1)
        draw.text((x+cell/2,y+cell/2-1), ch, font=arabic, fill="white" if chosen else ink, anchor="mm")
    label(762, 670, "Marked cells read Bahá, letters 49, 57, 65, 73.", 25)
    label(762, 711, "A 9 × 9 grid was imposed on the prose.", 25)
    image.save(HERE/"circle-and-grid.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aqdas_xhtml", type=Path)
    parser.add_argument("--latin-font", type=Path, default=Path("/System/Library/Fonts/Supplemental/Arial.ttf"))
    parser.add_argument("--arabic-font", type=Path, default=Path("/System/Library/Fonts/GeezaPro.ttc"))
    args = parser.parse_args()
    draw_figure(args.aqdas_xhtml, args.latin_font, args.arabic_font)
