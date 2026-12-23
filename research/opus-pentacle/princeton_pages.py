"""Crops of the public Princeton openings. See princeton-plan.md."""
from pathlib import Path
import sys,json
from body_rows import display,frame,sha,TYPES
from plate_pages import request

CHECKS=["pr09s80.jpg","pr09s81.jpg","pr40s162.jpg","pr40s163.jpg"]
DIGESTS=[
    "f58e754a4985412b18aa65c2768ab7c2dc26d15fc5294b2a69a722e925e96f15",
    "4844778990fb863dcbdd1b6f0ae26f0fdb94dc697d8ea4fdcb5e264dfa013635",
    "bfa4b4e1e46514ed9d859de78a3260e2ed0d736a6274fe693a463d8f458526a0",
    "32e1527d96e069fb4ac7280292cd500b76166e9f1a398d7f81c9638958f417b5"
]
BOXES=[[0.144,0.119,0.474,0.93],[0.527,0.12,0.854,0.936],[0.149,0.125,0.49,0.926],[0.52,0.122,0.851,0.916]]


def assignment():
    for n in range(16):
        group=("borage","hyssop")[n//8]
        item=(n+int(n>=8))%4
        yield group,"scribe-"+TYPES[n%8],item,4+(n//4+item)%3


def cardset(plates):
    from PIL import Image
    cards={}
    for i,(name,h,box) in enumerate(zip(CHECKS,DIGESTS,BOXES)):
        src=plates/name
        assert sha(src.read_bytes())==h
        im=Image.open(src).convert("RGB")
        w,z=im.size
        assert w==3420
        a,b,c,d=box
        cards[i]=im.crop((round(w*a),round(z*b),round(w*c),round(z*d)))
    for k in range(4,7):
        cards[k]=display(frame(plates,k+2),k+2)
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
            code=sha(f"opening/{batch}/{role}/{i}".encode())[:12]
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
