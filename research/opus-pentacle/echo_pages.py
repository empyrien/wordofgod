"""First readings from the two prayers in parallel. See echo-pages.md."""
from pathlib import Path
import sys,json
from body_rows import display,frame,sha,TYPES
from plate_pages import request

import ink_pages
CHECKS=[f"panj{j}.jpg" for j in (162,163,164,388,389)]+[ink_pages.SOURCE]
DIGESTS=[
    "37921fbfc8711c2772bba238a3eae72abeba7b524997d57dc49e717161a5e713",
    "bc578b9ab95d583d42ee6c2c9b8f2df33566b55d5dd7fd9a6370fbb1a3937c15",
    "2036e68289a570477deb84bfbb067bc1304a61d5806d9567ee22fd5a8f49f05c",
    "ef7f15da6cb574dde03b241e995e923b3452b25e854735d0cde710fac2324acf",
    "8c4774ebd47449e66f0e75451f1f9d6ddfc5b495f58a61cd8bfabd8b8315f96c",
    ink_pages.CHECKS[ink_pages.SOURCE],
]


def assignment():
    for n in range(24):
        group=("swift","swan","rail")[n//8]
        item=n%6
        yield group,"scribe-"+TYPES[n%8],item,6+(n//6+item)%3


def cardset(plates):
    from PIL import Image
    cards={}
    for i,(name,h) in enumerate(zip(CHECKS,DIGESTS)):
        src=plates/name
        assert sha(src.read_bytes())==h
        if i==5:
            import pypdfium2 as pdf
            with pdf.PdfDocument(src) as book:
                leaf=book[265]
                w,_=list(leaf.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE]))[0].get_px_size()
                im=leaf.render(scale=2*w/leaf.get_width()).to_pil().convert("RGB")
                cards[5]=im.crop((im.width//2-35,0,im.width,im.height))
            continue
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
            code=sha(f"gleam/{batch}/{role}/{i}".encode())[:12]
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
