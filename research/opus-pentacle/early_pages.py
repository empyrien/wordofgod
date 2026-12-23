"""Two full print leaves and the existing control details. See early-print-plan.md."""
from pathlib import Path
import json,sys
from body_rows import sha,display,frame,TYPES
from plate_pages import request

CHECKS={"panj145.jpg":"4ad6353b0dbcd328451073d4e68c9b25ded9465ecd6628f717dab101d23f6f66",
        "panj146.jpg":"153f854a51c8b31e5261bf63b66f4dc557fa13206f0079ac4139c1e8447dd4fd"}


def make(plates,dest,manifest):
    from PIL import Image
    cards={}
    for i,(name,h) in enumerate(CHECKS.items()):
        assert sha((plates/name).read_bytes())==h
        im=Image.open(plates/name).convert("RGB")
        w,z=im.size
        cards[i]=im.resize((3*w,3*z),Image.Resampling.NEAREST)
    for k in range(6,9):
        cards[k]=display(frame(plates,k),k)
    dest.mkdir()
    group="tern"
    folder=dest/group
    folder.mkdir()
    rows={}
    for j,tag in enumerate(TYPES):
        role="scribe-"+tag
        items={}
        for i in (j%2,6+(j%3)):
            code=sha(f"glass/{j}/{i}".encode())[:12]
            f=folder/(code+".png")
            cards[i].save(f)
            items[code]=dict(pin=i,sha256=sha(f.read_bytes()))
        task=request(items).encode()
        (dest/(group+"-"+role+".txt")).write_bytes(task)
        rows[role]=dict(items=items,prompt=sha(task))
    manifest.parent.mkdir(exist_ok=True)
    with manifest.open("x",encoding="utf8") as f:
        json.dump(dict(batches={group:rows},inputs=CHECKS),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    make(*(Path(x)for x in sys.argv[1:]))
