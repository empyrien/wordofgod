"""Read two physical copies of XI.14 and XI.16. See two-notes-check.md.
python3 -B delivery_pages.py PLATES NEW_LOCAL_DIR NEW_SHEET
"""
from pathlib import Path
import json,sys
from body_rows import TYPES,frame,sha,display
from plate_pages import request

PDF="6debbb38146519d42f6a00ae623f2d627c45efa832c7a74ced8b0688cf84d46c"
PICTURES=[
 ("inba29.pdf",PDF,(709,98,1206,1017),2),
 ("inba29.pdf",PDF,(231,98,734,1017),2),
 ("ha396.jpg","5813fd081ed54c64f6980d63c0dacfd26e5732f00425f15b4252a8e23f7773f8",(0,707,1002,1228),2),
 ("ha397.jpg","43045da87614597dbf1d90e48efd513aa038eb5fb5567c916635d4dbe5946761",(0,568,871,1290),2),
 ("ha398.jpg","a9b23c78177f0984fa40005ee76e642970a6cd3553a6b6906e563f9de9f1a9b2",(0,0,825,1252),1),
 ("ha405.jpg","7558b2337d07203dd377cbdeed808c4733c80b584e12e2117db3e86c1b3ba3fd",(0,289,843,1085),2),
 ("ha406.jpg","b1b684787bc12be339478302bff41c1ecc0d287a45787a0c29f4cbfc3334de6e",(0,195,880,1195),2),
 ("ha407.jpg","450e56205199077a2fa736b06c29952e40743dfad7855286c14b1442c3f1e12e",(0,0,901,1335),1),
]
GROUPS=("almond","reed","honey","rye")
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
        if i<2:
            import pypdfium2 as pdf
            with pdf.PdfDocument(src) as volume:
                p=volume[276]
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
