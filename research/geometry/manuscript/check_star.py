"""Audit the marked chambers and render the horizontal stroke for manual inspection."""
import argparse
import csv
import hashlib
import logging
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
DIGEST = "972805cd07a9b7381c22f1d0f15d950d1b92984c80cad1a9c4fbddf5eca21d49"
# Hand-marked x-positions in the 1655 × 2475 unannotated photograph, PDF page 2.
HORIZONTAL_WORD = (64, 209, 341, 472, 583, 714, 855, 994, 1125, 1264, 1410, 1556)
NAMES = {"head":"الله","center":"محمد","left":"فاطمة","right":"علي","lower left":"حسين","lower right":"حسن"}
NAME_VALUES = {"ا":1,"د":4,"ه":5,"ة":5,"ح":8,"ط":9,"ي":10,"ل":30,"م":40,"ن":50,"س":60,"ع":70,"ف":80}


def marked_centers(im, blue_max):
    """Four-connected components in the gold interiors, in the plate's original pixels."""
    pixels = im.convert("RGB").load()
    mask = set()
    for y in range(im.height):
        for x in range(im.width):
            red, green, blue = pixels[x,y]
            if red > 225 and 150 < green < 230 and blue < blue_max and red-green > 15:
                mask.add((x,y))
    centers = []
    while mask:
        component = [mask.pop()]
        for x,y in component:
            for point in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
                if point in mask:
                    mask.remove(point)
                    component.append(point)
        if len(component) >= 5:
            centers.append(tuple(round(sum(a)/len(a),2) for a in zip(*component)))
    return sorted(centers, key=lambda xy:(xy[1],xy[0]))


def region(x,y):
    """Classify the widely separated gold-dot clusters on this specific annotated plate."""
    if y < 195:
        return "head"
    if y > 450:
        return "lower left" if x < 215 else "lower right"
    if x < 138:
        return "left"
    if x > 304:
        return "right"
    return "center"


def inspection_strips(im, out_path):
    # Keep a clean view of the Arabic writing; markers sit above each instance.
    canvas = Image.new("RGB", (1100, 545), "#fffdf9")
    draw = ImageDraw.Draw(canvas)
    for font_name in ("Arial.ttf","DejaVuSans.ttf"):
        try:
            title, label, small = (ImageFont.truetype(font_name,size) for size in (25,17,14))
            break
        except OSError:
            continue
    else:
        title, label, small = (ImageFont.load_default(size=size) for size in (25,17,14))
    draw.text((18, 10), "The horizontal stroke of the Báb’s Star Tablet", font=title, fill="#162d37")
    draw.text((18, 50), "Or 6887  ·  twelve sightings of the refrain’s final word  ·  left-to-right strips in sheet order",
              font=label, fill="#364957")
    # Original crop covers the complete left-to-right span. Equal-width strips kept at a common scale.
    bounds = [0,550,1100,1655]
    for row, (start, end) in enumerate(zip(bounds,bounds[1:])):
        top = 91 + 136*row
        scale = 1065/555
        strip = im.crop((start,814,end,855+14*row//2))
        resized = strip.resize((round(strip.width*scale),round(strip.height*scale)), Image.Resampling.LANCZOS)
        canvas.paste(resized,(18,top+22))
        for idx,x in enumerate(HORIZONTAL_WORD,1):
            if start <= x < end:
                px = 18 + round((x-start)*scale)
                draw.text((px,top),str(idx),anchor="mt",font=small,fill="#174f69")
                draw.polygon([(px-3,top+15),(px+3,top+15),(px,top+21)], fill="#227a8d")
    draw.text((18, 510), "British Library Or 6887, reproduced by Aqiqi and Lawson (2021), PDF p. 2. Markers added for this count.",
              font=small, fill="#364957")
    canvas.save(out_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path,help="Aqiqi and Lawson (2021), from the link in README.md")
    parser.add_argument("--image",type=Path,help="write a magnified, numbered inspection strip")
    args = parser.parse_args()
    if hashlib.sha256(args.pdf.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError("Source edition differs from the recorded PDF")
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    pdf = PdfReader(args.pdf)
    raw = pdf.pages[1].images[0].image
    annotated = next(img.image for img in pdf.pages[16].images if img.image.size==(451,665))
    if raw.size!=(1655,2475):
        raise ValueError("Unexpected dimensions for the unannotated photograph")
    centers = marked_centers(annotated,40)
    counts = Counter(region(x,y) for x,y in centers)
    print("Chambers from published gold marks:",dict(counts))
    print("Written name values:",{location:sum(NAME_VALUES[c] for c in name) for location,name in NAMES.items()})
    for cutoff in (15,25,60,80):
        check = Counter(region(x,y) for x,y in marked_centers(annotated,cutoff))
        if counts!=check:
            raise ValueError(f"Counts changed under the sensitivity check at {cutoff}")
    with (HERE/"chamber_marks.csv").open("w",newline="",encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(["plate_x_px","plate_y_px","chamber"])
        writer.writerows((x,y,region(x,y)) for x,y in centers)
    if args.image:
        inspection_strips(raw,args.image)
    print("Hand-read refrain endings, horizontal frame:",HORIZONTAL_WORD)


if __name__ == "__main__":
    main()
