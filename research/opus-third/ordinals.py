"""Reproduce the details for ordinals-plan.md.
python3 -B ordinals.py PLATES NEW_ROOT NEW_MANIFEST
Same absolute box conventions and prompt as near_bits.py. No turn or rotation.
"""
from collections import Counter
from pathlib import Path
import json
import sys
from PIL import Image
import pypdfium2 as pdf
from copy_bits import TYPES,digest
from near_bits import prompt

BATCHES=["cypress","juniper","lichen","dahlia","sorrel","thrush"]
CASES={
    "B1":["pr30c25.jpg",1,3,[[0,[704,705,1549,986],[1410,818,1546,881]]]],
    "B2":["pr30c105.jpg",1,3,[[0,[1814,608,2573,844],[2201,747,2325,811]]]],
    "B3":["asmf64.jpg",1,5,[[0,[17,552,402,784],[148,648,254,693]]]],
    "B4":["asmf311.jpg",1,5,[[0,[29,490,393,627],[49,490,116,554]]]],
    "B5":["asm238.jpg",1,5,[[0,[451,451,796,598],[458,453,528,511]]]],
    "B6":["asm47.jpg",1,5,[[0,[14,397,359,594],[16,461,121,519]]]],
    "A1":["pr30c105.jpg",1,3,[[0,[870,1636,1721,1863],[1364,1639,1450,1715]]]],
    "A2":["pr30c102.jpg",1,3,[[0,[897,250,1740,498],[1488,298,1598,373]]]],
    "A3":["asm46.jpg",1,5,[[0,[439,220,789,445],[712,346,781,404]]]],
    "A4":["asmf62.jpg",1,5,[[0,[11,293,400,521],[85,368,154,435]]]],
    "A5":["pr2c6.jpg",1,4,[[0,[1252,798,1949,978],[1768,865,1858,936]]]],
    "A6":["asmf59.jpg",1,5,[[0,[18,513,391,756],[266,614,348,682]]]]}


def render(plates,code,narrow):
    name,scale,zoom,regions=CASES[code]
    images=[]
    for n,large,small in regions:
        if n:
            with pdf.PdfDocument(plates/name) as f:
                im=f[n-1].render(scale=scale).to_pil().convert("RGB")
        else:
            im=Image.open(plates/name).convert("RGB")
        for i,length in enumerate(im.size):
            assert 0<=large[i]<=small[i]<small[i+2]<=large[i+2]<=length,(code,i,large,small,length)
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
    for i in range(48):
        rep,spot=divmod(i,6)
        cards=[("B"+str(1+spot),bool(rep%2)),
               ("A"+str(1+(spot+rep//2)%6),bool((rep+spot)%2))]
        assert CASES[cards[0][0]][0]!=CASES[cards[1][0]][0]
        count.update(cards)
        yield BATCHES[i//8],"scribe-"+TYPES[i%8],cards
    assert len(count)==len(CASES)*2 and set(count.values())=={4}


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
            code=digest(f"ordinals-1/{batch}/{role}/{key}".encode())[:12]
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
