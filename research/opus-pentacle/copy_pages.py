"""Read two physical copies of IX.15 and X.4–5. See second-copy-orders.md.
python3 -B copy_pages.py PLATES NEW_LOCAL_DIR NEW_SHEET
"""
from pathlib import Path
import json,sys
from body_rows import TYPES,frame,sha,display
from plate_pages import request

PDF="6debbb38146519d42f6a00ae623f2d627c45efa832c7a74ced8b0688cf84d46c"
PICTURES=[
 ("inba29.pdf",PDF,(240,100,729,583),3),
 ("inba29.pdf",PDF,(220,79,721,553),3),
 ("inba29.pdf",PDF,(732,189,1207,740),3),
 ("ha190.jpg","4d31ec4c6310a2dbe78c2fb752332f05bb8fbb33b214ce810a4a4cc1e153f78c",(0,743,946,1273),2),
 ("ha191.jpg","158f4f7da4bb6165c9ef9f57072271671510a46de220c52918add13df83175cd",(0,411,841,1242),2),
 ("ha238.jpg","b86476fae037252e0b0cb6d40efe1448b525ab9b79b698fd9159d268edc7c7db",(0,515,880,1249),2),
 ("ha239.jpg","c6c26a65008647752471ca6a3b5efd4ab4c6124c54143fefa71fde522af32641",(0,0,848,449),2),
 ("ha244.jpg","d0dc9c097ac84f2b775f3f667bff64565a87dce3b0c6435b35574cf8984e0961",(0,98,840,1034),2),
]
GROUPS=("marsh","pond","crest","shell")
CONTROL_OFFSET=2
HASHES={f:h for f,h,_,_ in PICTURES}


def assignment():
    for j in range(32):
        yield GROUPS[j//8],"scribe-"+TYPES[j%8],(j+3*(j//8))%8,8+((j//8+j%8)%3)


def prompt(items):
    return request(items).replace("For a whole page keep", "On an extract with more than three lines give all visible text, marking any partly clipped line at the top or bottom in the notes. Record any words placed above or below their line at their apparent position and specify location and confidence in notes. For a whole page keep").replace("Do not complete from memory.", "For slanting or overlapping text read the main lines first, then any line at another angle separately with MARGIN. Keep repetitions as printed even if a word looks repeated by mistake. Do not complete from memory.")


def make(plates,dest,sheet):
    from PIL import Image
    dest.mkdir()
    cards={}
    for i,(filename,h,crop,zoom) in enumerate(PICTURES):
        src=plates/filename
        assert sha(src.read_bytes())==h
        if i<3:
            import pypdfium2 as pdf
            with pdf.PdfDocument(src) as volume:
                p=volume[(133,166,170)[i]]
                image=p.render(scale=1500/p.get_width()).to_pil().convert("RGB").crop(crop)
        else:
            with Image.open(src)as f:image=f.convert("RGB").crop(crop)
        cards[i]=image.resize(tuple(size*zoom for size in image.size),Image.Resampling.NEAREST)
    for k in range(6,9):cards[k+CONTROL_OFFSET]=display(frame(plates,k),k)
    batches={}
    for group,role,index,control in assignment():
        folder=dest/group
        folder.mkdir(exist_ok=True)
        items={}
        for i in (index,control):
            lab=sha(f"pages/{group}/{role}/{i}".encode())[:12]
            dst=folder/(lab+".png")
            cards[i].save(dst)
            items[lab]=dict(pin=i,sha256=sha(dst.read_bytes()))
        task=prompt(items).encode()
        (dest/(group+"-"+role+".txt")).write_bytes(task)
        batches.setdefault(group,{})[role]=dict(items=items,prompt=sha(task))
    sheet.parent.mkdir(exist_ok=True)
    with sheet.open("x",encoding="utf8")as out:
        json.dump(dict(batches=batches,inputs=HASHES),out,sort_keys=True,indent=1)
        out.write("\n")


if __name__=="__main__":
    make(*map(Path,sys.argv[1:]))
