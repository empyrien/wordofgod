"""Reproduce the details for ascenders-plan.md.
python3 -B ascenders.py PLATES NEW_ROOT NEW_MANIFEST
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

BATCHES=["aspen","elm","birch","fir","larch","cedar"]
CASES={
    "B1":["berc311.jpg",1,4,[[0,[442,442,1161,663],[1037,571,1155,658]]]],
    "B2":["berc311.jpg",1,4,[[0,[438,442,894,573],[443,447,500,548]]]],
    "B3":["berc311.jpg",1,4,[[0,[439,570,1041,661],[943,573,1041,659]]]],
    "B4":["berc308.jpg",1,4,[[0,[146,545,858,643],[291,559,401,642]]]],
    "B5":["berc311.jpg",1,4,[[0,[442,714,1162,808],[945,719,1045,804]]]],
    "B6":["berc311.jpg",1,4,[[0,[447,1510,1168,1598],[654,1520,730,1596]]]],
    "A1":["ia7.pdf",12,4,[[69,[1436,991,1862,1219],[1557,1104,1639,1161]]]],
    "A2":["ia18.pdf",8,4,[[213,[771,715,1207,859],[931,772,1042,857]]]],
    "A3":["ia73.pdf",2,5,[[30,[564,194,829,278],[741,240,776,270]]]],
    "A4":["ia51.pdf",5,5,[[158,[95,493,588,592],[407,547,448,590]]]],
    "A5":["ia35.pdf",8,5,[[73,[299,104,711,207],[513,111,565,157]]]],
    "A6":["bb343.pdf",2,4,[[112,[40,534,680,617],[437,563,487,610]]]],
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
            code=digest(f"vertical-stroke-1/{batch}/{role}/{key}".encode())[:12]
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
