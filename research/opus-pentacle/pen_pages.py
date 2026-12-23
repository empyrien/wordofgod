"""First readings from the public printed text. See pen-pages-plan.md."""
from pathlib import Path
import sys,json
from body_rows import display,frame,sha,TYPES
from plate_pages import request

CHECKS=[f"panj{j}.jpg" for j in range(369,375)]
DIGESTS=[
    "f004ffde1d730f9b5f667a243b28574b4e8e9ed86731c814114420291a9624f5",
    "835cf8a308ac243b79e14d9cc31706812247e188c938f34b1e22786f2c7b5876",
    "eee7e58a827191ca7d1f4614a42cfc32c8c04d5df0f9e85d5b2ed66b9bc82128",
    "6249b849347b2703fbf344b0366ffc5f2f0319941bb8115b9ce1c520f6c44210",
    "5305cc5501698fcaefe4c87482d3f7dd0bfffd0ee7c77e7fbc190173e664e243",
    "cb753f87915c5d8ac4474f8c6a46b4b22bcea45e6566ff7fbf4e81f1afc21696"
]


def assignment():
    for n in range(24):
        group=("plover","lark","wren")[n//8]
        item=n%6
        yield group,"scribe-"+TYPES[n%8],item,6+(n//6+item)%3


def cardset(plates):
    from PIL import Image
    cards={}
    for i,(name,h) in enumerate(zip(CHECKS,DIGESTS)):
        src=plates/name
        assert sha(src.read_bytes())==h
        im=Image.open(src).convert("RGB")
        w,z=im.size
        cards[i]=im.resize((3*w,3*z),Image.Resampling.NEAREST)
    for k in range(6,9):
        cards[k]=display(frame(plates,k),k)
    return cards


def make(plates,dest,manifest):
    cards=cardset(plates)
    rows={}
    dest.mkdir()
    for batch,role,j,cal in assignment():
        folder=dest/batch
        folder.mkdir(exist_ok=True)
        items={}
        for i in (j,cal):
            code=sha(f"motions/{batch}/{role}/{i}".encode())[:12]
            dst=folder/(code+".png")
            cards[i].save(dst)
            items[code]=dict(pin=i,sha256=sha(dst.read_bytes()))
        task=request(items).encode("utf8")
        (dest/(batch+"-"+role+".txt")).write_bytes(task)
        rows.setdefault(batch,{})[role]=dict(items=items,prompt=sha(task))
    manifest.parent.mkdir(exist_ok=True)
    with manifest.open("x",encoding="utf8") as f:
        json.dump(dict(batches=rows,inputs=dict(zip(CHECKS,DIGESTS))),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    make(*(Path(x) for x in sys.argv[1:]))
