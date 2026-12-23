"""Transcription cards for INBA 6007C. See ink-witness-plan.md."""
import json,sys
from pathlib import Path
from body_rows import display,frame,sha,TYPES
from plate_pages import request

SOURCE="inba6007c.pdf"
CHECKS={SOURCE:"59f0f444e12b31721365a81812f9ddb1c1cf9c2a42263d0f881053cf39a5eb72"}
TEAMS=("bison","elk","lynx","moose","fox")


def assignment():
    for n in range(40):
        j=505+n%10
        yield TEAMS[n//8],"scribe-"+TYPES[n%8],j,6+(n//10+j)%3


def cardset(plates):
    from PIL import Image
    import pypdfium2 as pdf
    assert sha((plates/SOURCE).read_bytes())==CHECKS[SOURCE]
    cards={}
    with pdf.PdfDocument(plates/SOURCE)as book:
        for i in range(253,258):
            page=book[i-1]
            obj=list(page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE]))
            assert len(obj)==1
            w,h=obj[0].get_px_size()
            im=page.render(scale=2*w/page.get_width()).to_pil().convert("RGB")
            w,h=im.size
            for j,(a,b) in enumerate(((w//2-35,w),(0,w//2+35))):
                cards[i*2-1+j]=im.crop((a,0,b,h))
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
            code=sha(f"field/{batch}/{role}/{i}".encode())[:12]
            dst=folder/(code+".png")
            cards[i].save(dst)
            items[code]=dict(pin=i,sha256=sha(dst.read_bytes()))
        task=request(items).encode("utf8")
        (dest/(batch+"-"+role+".txt")).write_bytes(task)
        rows.setdefault(batch,{})[role]=dict(items=items,prompt=sha(task))
    manifest.parent.mkdir(exist_ok=True)
    with manifest.open("x",encoding="utf8") as f:
        json.dump(dict(batches=rows,inputs=CHECKS),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    make(*(Path(x)for x in sys.argv[1:]))
