"""Render only the two (different) pages of the second copy and known controls."""
from pathlib import Path
import sys,json
from body_rows import display,frame,sha,TYPES
from plate_pages import request

CHECKS=["mki4500.pdf"]
DIGESTS=["0a96a12860882f3284f25deb52fb7802b6cc4f88935141b8edf1bfba6ea1fc85"]


def assignment():
    for j,t in enumerate(TYPES):
        yield "mullein","scribe-"+t,j%2,2+(j//2+j%2)%3


def cardset(plates):
    import pypdfium2 as pdf
    src=plates/CHECKS[0]
    assert sha(src.read_bytes())==DIGESTS[0]
    with pdf.PdfDocument(src) as d:
        cards={}
        for j,box in enumerate([(256,256,1140,2018),(1290,250,2188,2010)]):
            page=d[64+j].render(scale=1).to_pil().convert("RGB")
            assert page.size==(2472,2118)
            cards[j]=page.crop(box)
    for k in range(2,5):
        cards[k]=display(frame(plates,k+4),k+4)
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
            code=sha(f"codex/{batch}/{role}/{i}".encode())[:12]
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
