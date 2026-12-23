"""Make the eight cards from the cited public sources. No ink supplied here."""
from pathlib import Path
from math import hypot
import sys,json
from body_rows import frame, display, TYPES, sha
from plate_pages import request

SETS=("tansy","myrtle","clove","sorrel")
CHECKS=["AHDA.pdf","jaza151.jpg","jaza152.jpg","jaza153.jpg"]
DIGESTS=["7357e55d45c95d56fa961e4049b98596f9b9272a4fdc76b053aad5ef340bf74a",
         "07f247ea3a657f50f655d44c7b40630170e0a13c7ff7769afed5526a33341d0c",
         "d26737e6dd27bf9a05d99a6e531d51c7ac3125bcb117a3b6d5ecbfac2e7b80b0",
         "8d95744fc50082c30f5e9fdc4f04147b8dc72fbbdea32c3ff17cb5ca57f006a4"]


def stroke(im,i,scale=2,ypad=28,extra=14):
    from PIL import Image
    locs=[(325,91),(135,802),(522,335),(118,354),(528,786)]
    a,b=locs[i]
    x,y=locs[(i+1)%5]
    length=hypot(a-x,b-y)
    dx=(a-x)/length
    dy=(b-y)/length
    c,d=dx/scale,dy/scale
    box=tuple(4*v for v in (c,-d,x-extra*dx+ypad*dy,d,c,y-extra*dy-ypad*dx))
    return im.transform((round((length+extra*2)*scale),2*ypad*scale),Image.Transform.AFFINE,box,
                        resample=Image.Resampling.BICUBIC,fillcolor="white")


def cardset(root):
    from PIL import Image
    import pypdfium2 as pdf
    for fn,h in zip(CHECKS,DIGESTS):
        assert sha((root/fn).read_bytes())==h
    with pdf.PdfDocument(root/"AHDA.pdf") as d:
        page=d[483].render(scale=4.4).to_pil().convert("RGB")
        cards={j:stroke(page,j) for j in range(5)}
    for i in range(3):
        im=Image.open(root/CHECKS[1+i]).convert("RGB")
        cards[5+i]=im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST)
        cards[8+i]=display(frame(root,6+i),6+i)
    return cards


def assignment():
    for i,group in enumerate(SETS):
        for j,s in enumerate(TYPES):
            slot=(j+3*i)%8
            yield group,"scribe-"+s,slot,8+(slot+i)%3


def make(plates,dest,manifest):
    cards=cardset(plates)
    batches={}
    dest.mkdir()
    for batch,role,j,cal in assignment():
        folder=dest/batch
        if not folder.is_dir():
            folder.mkdir()
        items={}
        for i in (j,cal):
            code=sha(f"closing/{batch}/{role}/{i}".encode())[:12]
            dst=folder/(code+".png")
            cards[i].save(dst)
            items[code]=dict(pin=i,sha256=sha(dst.read_bytes()))
        task=request(items).encode("utf8")
        (dest/(batch+"-"+role+".txt")).write_bytes(task)
        batches.setdefault(batch,{})[role]=dict(items=items,prompt=sha(task))
    manifest.parent.mkdir(exist_ok=True)
    with manifest.open("x",encoding="utf8") as f:
        json.dump(dict(batches=batches,inputs=dict(zip(CHECKS,DIGESTS))),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    make(*(Path(x) for x in sys.argv[1:]))
