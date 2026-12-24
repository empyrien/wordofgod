"""Three writing directions and a short litany. See ten-rows-plan.md and written-pages.md. All originals remain outside Git.
python3 -B written_pages.py PLATES NEW_LOCAL_DIR NEW_SHEET
"""
from pathlib import Path
import json,sys
from body_rows import TYPES,frame,sha,display
from plate_pages import request

PDF="6debbb38146519d42f6a00ae623f2d627c45efa832c7a74ced8b0688cf84d46c"
PICTURES=[
 ("inba29.pdf",PDF,(249,117,748,1025),2),
 ("inba29.pdf",PDF,(699,107,1170,993),2),
 ("panj302.jpg","5ca7ab40336b7b37fdda36971bc9f7fafd6de3c194c6298d520bf6d360f1f470",(0,0,377,700),3),
 ("pst3_85w0.jpg","831a8f128ecb7fb26691d061a76ac09b4b3d21d71f737428ad6532cd4e4d8af4",(478,1186,1280,1667),2),
 ("taba54.jpg","904d0c55df8fe34b8773ff1f8d44bf211f6c22236393946cc198cda7ca0a5c9f",(0,395,431,728),4),
 ("qism19.jpg","0950d5a1b21fcefffa4dcdf678e17f4cf3a9d4b04e5acff60a53827a3f4f04f1",(80,475,643,1003),3),
]
GROUPS=("arch","lily","willow")
HASHES={f:h for f,h,_,_ in PICTURES}


def assignment():
    for j in range(24):
        yield GROUPS[j//8],"scribe-"+TYPES[j%8],j%6,6+((j//6+j%6)%3)


def prompt(items):
    return request(items).replace("For a whole page keep", "On an extract with more than three lines give all visible text, marking any partly clipped line at the top or bottom in the notes. For a whole page keep").replace("Do not complete from memory.", "For slanting or overlapping text read the main lines first, then any line at another angle separately with MARGIN. Keep repetitions as printed even if a word looks repeated by mistake. Do not complete from memory.")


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
                p=volume[282+i]
                image=p.render(scale=1500/p.get_width()).to_pil().convert("RGB").crop(crop)
        else:
            with Image.open(src)as f:image=f.convert("RGB").crop(crop)
        if i==5:
            image=image.rotate(29,expand=True,fillcolor="white")
        cards[i]=image.resize(tuple(size*zoom for size in image.size),Image.Resampling.NEAREST)
    for k in range(6,9):cards[k]=display(frame(plates,k),k)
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
