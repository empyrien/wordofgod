"""Reproduce the details for particle-plan.md.
python3 -B particle.py PLATES NEW_ROOT NEW_MANIFEST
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

BATCHES=["birch","alder","juniper"]
CASES={
 "B1": [
  "pr3c203.jpg",
  1,
  6,
  [
   [
    0,
    [
     878,
     799,
     1144,
     851
    ],
    [
     892,
     805,
     1035,
     848
    ]
   ]
  ]
 ],
 "A1": [
  "pr3c203.jpg",
  1,
  6,
  [
   [
    0,
    [
     751,
     611,
     1083,
     672
    ],
    [
     870,
     619,
     978,
     665
    ]
   ]
  ]
 ],
 "B2": [
  "pr3c203.jpg",
  1,
  6,
  [
   [
    0,
    [
     1144,
     796,
     1357,
     853
    ],
    [
     1145,
     803,
     1265,
     847
    ]
   ]
  ]
 ],
 "A2": [
  "pr3c203.jpg",
  1,
  6,
  [
   [
    0,
    [
     672,
     669,
     814,
     714
    ],
    [
     729,
     673,
     785,
     711
    ]
   ]
  ]
 ],
 "B3": [
  "pr3c203.jpg",
  1,
  6,
  [
   [
    0,
    [
     675,
     803,
     864,
     853
    ],
    [
     686,
     808,
     798,
     852
    ]
   ]
  ]
 ],
 "A3": [
  "pr3c203.jpg",
  1,
  6,
  [
   [
    0,
    [
     671,
     711,
     933,
     764
    ],
    [
     771,
     720,
     833,
     761
    ]
   ]
  ]
 ]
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
    for i in range(24):
        rep,spot=divmod(i,3)
        control=(spot+1+rep//4)%3
        cards=[("B"+str(1+spot),bool(rep%2)),
               ("A"+str(1+control),bool((rep//2)%2))]
        assert spot!=control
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
            code=digest(f"particle-1/{batch}/{role}/{key}".encode())[:12]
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
