"""Measure and extract five straight rows on the publicly reproduced sparse prayer.
No original images are included. Coordinates are measured on the source JPEG,
in pixels from the top left. The black text itself is not redrawn.
"""
from pathlib import Path
from hashlib import sha256
import json
from math import hypot
import sys
from collections import Counter

NAMES=["head","left foot","right hand","left hand","right foot"]
SPOTS=[(2095,330),(918,4325),(4334,1645),(39,1828),(3610,4368)]
WAVE=("olive","maple","elm")
TYPES="silt salt leaf loam mica clay shale moss".split()
def sha(b):
    return sha256(b).hexdigest()


def xy(k):
    return SPOTS[k%5]


def line(k):
    x,y=xy(k)
    u,v=xy(k+1)
    length=hypot(x-u,y-v)
    return u,v,(x-u)/length,(y-v)/length,length


def at(k,j):
    a,b,c,d,t=line(k)
    x,y,u,v,l=line(j)
    cross=c*v-d*u
    return ((x-a)*v-(y-b)*u)/cross/t


def strip(im,k,rev=False):
    from PIL import Image
    x,y,c,d,length=line(k)
    pad,h=117,237
    size=round(length)+2*pad,2*h
    m=(c,-d,x-c*pad+d*h,d,c,y-d*pad-c*h)
    z=im.transform(size,Image.Transform.AFFINE,m,resample=Image.Resampling.BICUBIC,fillcolor="white")
    return z.transpose(Image.Transpose.ROTATE_180) if rev else z

CHECKS=[
 ("pr3c203.jpg",(665,797,1362,852)),
 ("panj450.jpg",(15,124,375,166)),
 ("pray099.jpg",(88,426,548,486)),
]


def frame(root,k):
    from PIL import Image
    if k<5:
        with Image.open(root/"protection.jpg") as im:
            return strip(im.convert("RGB"),k)
    if k==5:
        return Image.open(root/"original.jpg").convert("RGB").crop((0,806,1655,871))
    path,bounds=CHECKS[k-6]
    return Image.open(root/path).convert("RGB").crop(bounds)


def allocated():
    count=Counter()
    for i in range(24):
        replica,k=divmod(i,6)
        j=6+(k+replica)%3
        count[k]+=1
        count[j]+=1
        yield WAVE[i//8],"scribe-"+TYPES[i%8],(k,j)
    assert all(count[i]==(4 if i<6 else 8) for i in range(9))


def display(img,k):
    from PIL import Image
    if k<6:
        # Enlarged overlapping halves on separate rows, for the sole purpose of inspecting ink.
        if k==5:
            img=img.resize((img.width*2,img.height*2),Image.Resampling.NEAREST)
        out=Image.new("RGB",(1880,2*270+22),"white")
        margin=round(img.width*.04)
        for j,(a,b) in enumerate(((img.width//2-margin,img.width),(0,img.width//2+margin))):
            part=img.crop((a,0,b,img.height))
            part.thumbnail((1880,270),Image.Resampling.LANCZOS)
            out.paste(part,((1880-part.width)//2,j*292+(270-part.height)//2))
        return out
    return img.resize((img.width*2,img.height*2),Image.Resampling.NEAREST)


def prompt(cards):
    return """You are independently transcribing two fragments of old Arabic or Persian script for a scholarly collation. Your goal is the exact visible writing, not an interpretation. Use Read only to view each of these local files once, no listing, other files or tools.
"""+"\n".join("./"+c+".png" for c in cards)+"""
Follow the main near-horizontal line of writing from right to left. Ignore other marks and any writing that crosses it or lies above or below it. For the image with TWO ROWS the rows show the two halves of ONE line, with a small overlap. Start with its upper row, continue on its lower row and transcribe the overlap ONCE. In the single-row detail give only the complete middle line. Some writing may begin or end in mid-phrase. Retain any repetitions in the line. Do not complete from memory. Use Arabic script. Separate words as written to the extent possible. For an illegible word put ? in its place, indicate a partial doubtful reading in square brackets. Keep uncertainty and alternatives in the last two fields, and explicitly record recognition there if it occurred. No explanations or English glosses in the text field. Give only two rows and one header of literal tab separated values, in the order listed. No other text or code fences. Use file stems without .png for id. Confidence must be high, medium or low. Use a single - if no alternatives or notes.
id\ttext\tconfidence\talternatives\tnotes
"""


def make(plates,dest,manifest):
    hashes={file:sha((plates/file).read_bytes()) for file in
            sorted(["protection.jpg","original.jpg"]+[s for s,_ in CHECKS])}
    assert hashes["protection.jpg"]=="836ff3a99c0a3c70864d73750d12d43ac027892e89170efc720cee318923c7e0"
    dest.mkdir(exist_ok=False)
    manifest.parent.mkdir(exist_ok=True,parents=True)
    pictures={k:display(frame(plates,k),k) for k in range(9)}
    sheets={}
    for batch,role,cards in allocated():
        folder=dest/batch
        if batch not in sheets:
            sheets[batch]={}
            folder.mkdir()
        items={}
        for key in cards:
            code=sha(f"strokeA/{batch}/{role}/{key}".encode())[:12]
            name=folder/(code+".png")
            assert not name.exists()
            pictures[key].save(name)
            items[code]=dict(pin=key,sha256=sha(name.read_bytes()))
        text=prompt(sorted(items)).encode()
        (dest/(batch+"-"+role+".txt")).write_bytes(text)
        sheets[batch][role]=dict(items=items,prompt=sha(text))
    with manifest.open("x",encoding="utf8") as f:
        geo=[dict(start=xy(k),end=xy(k+1),pixels=round(line(k)[-1],2),
                  crossings=[round(1-at(k,j),5) for j in [k+2,k+3]]) for k in range(5)]
        json.dump(dict(hashes=hashes,geometry=geo,batches=sheets),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    make(*(Path(x) for x in sys.argv[1:]))
