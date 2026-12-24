"""Named-page checks. See invocation-witnesses.md. All originals remain outside Git.
python3 -B invocation_pages.py PLATES NEW_LOCAL_DIR NEW_SHEET
"""
from pathlib import Path
import json,sys
from body_rows import TYPES,frame,sha,display
from plate_pages import request

PICTURES=[
 ("pr3c92.jpg","7c186668cd97db8268606f03ab5ecd43f895accc73abf4479b0df38fa56542a2",(1240,1205,2068,1640),2),
 ("pr3c92.jpg","7c186668cd97db8268606f03ab5ecd43f895accc73abf4479b0df38fa56542a2",(482,180,1274,737),2),
 ("panj367.jpg","6488dbfbf1a2925caf8737ea659d12731f5e2eec9abb1b9c93e2f1be22b1b734",(0,0,350,700),3),
 ("panj368.jpg","12a42e09d957af49851852b711a764699b38bbae1a180f92048bec267bec2c44",(0,0,374,700),3),
 ("panj369.jpg","f004ffde1d730f9b5f667a243b28574b4e8e9ed86731c814114420291a9624f5",(0,0,371,700),3),
 ("pr2c149.jpg","a7fabda2a2a71238cfb8c37049a886d79f78dc556ed1df31d630a68ddeb851e5",(300,868,1081,1584),2),
]
GROUPS=("birch","rowan","cedarwood")
HASHES={f:h for f,h,_,_ in PICTURES}


def assignment():
    for j in range(24):
        yield GROUPS[j//8],"scribe-"+TYPES[j%8],j%6,6+((j//6+j%6)%3)


def prompt(items):
    return request(items).replace("For a whole page keep", "On an extract with more than three lines give all visible text, marking any partly clipped line at the top or bottom in the notes. For a whole page keep").replace("Do not complete from memory.", "Keep repetitions as printed even if a word looks repeated by mistake. Do not complete from memory.")


def make(plates,dest,sheet):
    from PIL import Image
    dest.mkdir()
    cards={}
    for i,(filename,h,crop,zoom) in enumerate(PICTURES):
        src=plates/filename
        assert sha(src.read_bytes())==h
        with Image.open(src)as f:
            image=f.convert("RGB").crop(crop)
            cards[i]=image.resize(tuple(size*zoom for size in image.size),Image.Resampling.NEAREST)
    for k in range(6,9):cards[k]=display(frame(plates,k),k)
    batches={}
    for group,role,index,control in assignment():
        folder=dest/group
        folder.mkdir(exist_ok=True)
        items={}
        for i in (index,control):
            lab=sha(f"calls/{group}/{role}/{i}".encode())[:12]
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
