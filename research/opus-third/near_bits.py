"""Reproduce the details for near-ink-plan.md.
python3 -B near_bits.py PLATES NEW_ROOT NEW_MANIFEST

One row per inscription. Filename, PDF scale (or rotation in degrees for
Harvard), final enlargement, list of (PDF page or 0, large box, small box).
Both boxes are absolute on the same page after rotation or rendering.
"""
from collections import Counter
from pathlib import Path
import json
import sys
from PIL import Image
import pypdfium2 as pdf
from copy_bits import TYPES,digest

BATCHES=["wheat","sedge","laurel","winter","pine","sage"]
CASES={
    "T1":["taba23.jpg",1,5,[[0,[29,533,296,570],[146,536,195,566]]]],
    "T2":["taba23.jpg",1,5,[[0,[73,407,296,442],[206,413,251,438]]]],
    "T3":["taba23.jpg",1,5,[[0,[37,438,296,471],[208,442,254,471]]]],
    "T4":["taba23.jpg",1,5,[[0,[37,438,296,471],[168,439,211,471]]]],
    "P1":["pr3c22.jpg",1,2,[[0,[1291,1456,1765,1519],[1401,1461,1495,1515]]]],
    "P2":["pr3c22.jpg",1,2,[[0,[1488,1457,1947,1519],[1569,1461,1641,1516]]]],
    "P3":["pr3c22.jpg",1,2,[[0,[1282,1408,1735,1467],[1436,1414,1536,1466]]]],
    "P4":["pr3c22.jpg",1,2,[[0,[843,1450,1188,1521],[947,1452,1031,1507]]]],
    "M1":["mba-ar-aub.pdf",3,1,[[311,[583,1032,1513,1494],[584,1115,1512,1379]]]],
    "M2":["mba-ar-aub.pdf",3,1,[[311,[583,1024,1514,1814],[584,1284,1513,1715]]]],
    "Z1":["sunTZ3.pdf",2,1,[[359,[300,1212,1275,1550],[301,1287,1275,1470]]]],
    "Z2":["sunTZ3.pdf",2,1,[[359,[300,1208,1275,1550],[300,1400,1275,1548]],[360,[102,114,1080,319],[102,128,1080,265]]]],
    "F1":["mba-ar-aub.pdf",3,1,[[306,[262,325,1398,676],[262,404,1398,583]]]],
    "F2":["mba-ar-aub.pdf",3,1,[[307,[459,425,1568,889],[459,580,1568,726]]]],
    "F3":["mba-ar-aub.pdf",3,1,[[308,[286,431,1411,876],[286,544,1411,725]]]],
    "F4":["mba-ar-aub.pdf",3,1,[[309,[441,547,1556,967],[441,695,1556,867]]]],
    "G1":["hg3.jpg",0,2,[[0,[147,234,741,583],[170,289,677,517]]]],
    "H1":["hg6.jpg",17,2,[[0,[55,65,793,591],[99,101,747,551]]]],
    "G2":["hg3.jpg",0,2,[[0,[147,424,741,773],[170,479,677,707]]]],
    "H2":["hg6.jpg",17,2,[[0,[153,417,890,943],[197,453,844,903]]]],
    "G3":["hg3.jpg",0,2,[[0,[147,614,741,963],[170,669,677,897]]]],
    "H3":["hg6.jpg",17,2,[[0,[251,769,987,1295],[295,805,941,1255]]]],
    "G4":["hg3.jpg",0,2,[[0,[147,804,741,1153],[170,859,677,1087]]]],
    "H4":["hg6.jpg",17,2,[[0,[349,1121,1084,1647],[393,1157,1038,1607]]]],
}


def render(plates,code,narrow):
    name,scale,zoom,regions=CASES[code]
    images=[]
    for n,large,small in regions:
        if n:
            with pdf.PdfDocument(plates/name) as f:
                im=f[n-1].render(scale=scale).to_pil().convert("RGB")
        else:
            im=Image.open(plates/name).convert("RGB")
            if code[0] in "GH" and scale:
                im=im.rotate(scale,resample=Image.Resampling.BICUBIC,expand=True,fillcolor="white")
        for i,length in enumerate(im.size):
            assert 0<=large[i]<=small[i]<small[i+2]<=large[i+2]<=length
        images.append(im.crop(small if narrow else large))
    if len(images)>1:
        assert len(images)==2
        left,rest=images
        detail=Image.new("RGB",(max(left.width,rest.width),left.height+26+rest.height),"white")
        detail.paste(left)
        detail.paste(rest,(0,left.height+26))
    else:
        detail=images[0]
    return detail.resize((detail.width*zoom,detail.height*zoom),Image.Resampling.NEAREST)


def allocation():
    count=Counter()
    for n,(first,second) in enumerate((
            ("T1 T2 T3 T4","P1 P2 P3 P4"),
            ("M1 M2 Z1 Z2","G1 G2 G3 G4"),
            ("H1 H2 H3 H4","F1 F2 F3 F4"))):
        for i in range(16):
            rep,at=divmod(i,4)
            cards=[(first.split()[at],bool(rep%2)),
                   (second.split()[(at+rep+1)%4],bool((rep//2+at)%2))]
            count.update(cards)
            yield BATCHES[2*n+i//8],"scribe-"+TYPES[i%8],cards
    assert len(count)==len(CASES)*2 and set(count.values())=={2}


def prompt(ids):
    return """Transcribe two separate, unrelated public details in Arabic script. Work alone. Ignore partial words at cropped edges. Read what is visible in order, preserving letters even if the result seems surprising. The image may be a word, a line, or a longer sample. If there is a wide white gap, read the part above it first. If writing slopes or turns, concentrate on the central lines, give the location of any reading in the notes and omit marginal writing. Do not infer a text, restore it from memory, modernize a form or add a letter. Use … for an edge, — for an illegible word or line. It is fine to report — if nothing can be read. Keep one best reading. State other possible readings separately and briefly explain any uncertain letters in English. Use — for no notes or alternatives.
Read is your only tool. Use it once for each of these two PNGs in your current directory, no other files or material. No delegation.
"""+"\n".join(k+".png" for k in ids)+"""
Return only tab-separated text, a header then one row per picture in the given order. No code fences. Use the filename without .png as id. Confidence is low, medium or high. Keep cells on one line with no tabs inside them.
id\ttext\tconfidence\talternatives\tnotes
"""


def make(plates,dest,manifest):
    hashes={file:digest((plates/file).read_bytes()) for file in sorted({v[0] for v in CASES.values()})}
    dest.mkdir(exist_ok=False)
    sheets={}
    for batch,role,cards in allocation():
        folder=dest/batch
        if batch not in sheets:
            sheets[batch]={}
            folder.mkdir()
        items={}
        for key,narrow in cards:
            code=digest(f"narrow-ink-1/{batch}/{role}/{key}".encode())[:12]
            name=folder/(code+".png")
            assert not name.exists()
            render(plates,key,narrow).save(name)
            items[code]=dict(pin=key,narrow=narrow,sha256=digest(name.read_bytes()))
        text=prompt(sorted(items)).encode()
        (dest/(batch+"-"+role+".txt")).write_bytes(text)
        sheets[batch][role]=dict(items=items,prompt=digest(text))
    with manifest.open("x",encoding="utf8") as f:
        json.dump(dict(hashes=hashes,layout=CASES,batches=sheets),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    make(*(Path(x) for x in sys.argv[1:]))
