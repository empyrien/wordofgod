"""Comparative readings of beauty and light. See light-witness-plan.md. All originals remain outside Git.
python3 -B light_pages.py PLATES NEW_LOCAL_DIR NEW_SHEET
"""
from pathlib import Path
import json,sys
from body_rows import TYPES,frame,sha,display
from plate_pages import request

PICTURES=[
 ("panj294.jpg","510493ce0bc8a8bee5e54ffd49e2f99eb4b4b549db102bec9c0ecfe18fb31271",(0,0,392,700),3),
 ("panj295.jpg","fa2dc220bb94a04859da61b80da276b2dcdefce638cef04edf4ce20e18004a4d",(0,0,373,700),3),
 ("panj255.jpg","4d52650078ed6b73430107db3222b94d8aa8dd0910eed7a5ee9efea4af5c8e96",(0,0,376,700),3),
 ("pst3_103w0.jpg","5dd4d653633c77af00b2914373844e14b79a3ba3dffec207a7e01037c4bec68e",(1248,1529,2028,1609),2),
]
GROUPS=("apricot","plum")
HASHES={f:h for f,h,_,_ in PICTURES}


def assignment():
    for j in range(16):
        yield GROUPS[j//8],"scribe-"+TYPES[j%8],j%4,6+((j//4+j%4)%3)


def prompt(items):
    return request(items).replace("For a whole page keep", "On an extract with more than three lines give all visible text, marking any partly clipped line at the top or bottom in the notes. For a whole page keep").replace("Do not complete from memory.", "If there is a gap between strips, the first strip precedes the lower strip in reading order. Keep repetitions as printed even if a word looks repeated by mistake. Do not complete from memory.")


def make(plates,dest,sheet):
    from PIL import Image
    dest.mkdir()
    cards={}
    for i,(filename,h,crop,zoom) in enumerate(PICTURES):
        src=plates/filename
        assert sha(src.read_bytes())==h
        with Image.open(src)as f:
            image=f.convert("RGB").crop(crop)
            if i==3:
                # Put the final line on the right above the following lines on the left.
                next_page=f.convert("RGB").crop((475,191,1255,686))
                plate=Image.new("RGB",(780,600),"white")
                plate.paste(image,(0,0));plate.paste(next_page,(0,105))
                image=plate
            cards[i]=image.resize(tuple(size*zoom for size in image.size),Image.Resampling.NEAREST)
    for k in range(6,9):cards[k]=display(frame(plates,k),k)
    batches={}
    for group,role,index,control in assignment():
        folder=dest/group
        folder.mkdir(exist_ok=True)
        items={}
        for i in (index,control):
            lab=sha(f"light/{group}/{role}/{i}".encode())[:12]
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
