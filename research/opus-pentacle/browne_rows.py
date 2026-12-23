"""Recreate the two sets of cropped details in browne-method.md."""
import sys, json
from pathlib import Path
from collections import Counter
from math import hypot

import body_rows as br
from body_rows import sha, CHECKS, TYPES

SPOTS=[(1694,615),(1060,2547),(2268,1128),(1095,1116),(2231,2560)]
LONG=("hazel","beech","rowan")
SHORT=("ash","willow","linden")
# Head, central area, viewer's left and right hands, then left and right feet.
BOXES=[(1634,836,1714,1030),(1639,1135,1708,1261),
       (1268,1142,1379,1258),(2015,1151,2098,1268),
       (1441,1878,1559,2032),(1852,1930,1950,2053)]


def upright(plates):
    import pypdfium2 as pdf
    from PIL import Image
    with pdf.PdfDocument(plates/"brownek.pdf") as doc:
        p=doc[102]
        a=p.render(scale=3300./792).to_pil().transpose(Image.Transpose.ROTATE_90)
        assert a.size==(2527,3301)
        return a.convert('RGB')


def row(image,k):
    old=br.SPOTS
    try:
        br.SPOTS=SPOTS
        a=br.strip(image,k)
        geo=dict(start=br.xy(k),end=br.xy(k+1),pixels=round(br.line(k)[-1],2),
            crossings=[round(1-br.at(k,j),5) for j in (k+2,k+3)])
        b=a.crop((27,120,a.width-27,a.height-120))
        return b,geo
    finally:
        br.SPOTS=old


def show(image,k,plates):
    from PIL import Image
    if k in (5,6,7,8):
        return br.display(br.frame(plates,k),k)
    if k<5:
        img=row(image,k)[0]
        return br.display(img.resize((img.width*2,img.height*2),Image.Resampling.NEAREST),k)
    a=image.crop(BOXES[k-9])
    return a.resize((a.width*4,a.height*4),Image.Resampling.NEAREST)


def assign():
    bias=Counter()
    for half,batches in enumerate([LONG,SHORT]):
        for i in range(24):
            batch=batches[i//8]
            j,k=divmod(i,6)
            obs=k+9*half
            cal=6+(k+j)%3
            bias[obs]+=1
            bias[cal]+=1
            yield batch,"scribe-"+TYPES[i%8],(obs,cal)
    assert all(bias[k]==(16 if k in (6,7,8) else 4) for k in range(15))


def directive(codes,short):
    out=br.prompt(codes)
    if short:
        a=out.index("Follow the main")
        b=out.index("Some writing may")
        out=out[:a]+("For a compact, vertically arranged detail give the central writing, "
            "reading from top down and writing each successive word in order. "
            "Ignore traces of other writing at the margins. For the horizontal detail "
            "give the single complete middle line from right to left. ")+out[b:]
    return out


def make(plates,dest,manifest):
    hashes={file:sha((plates/file).read_bytes()) for file in
            sorted(["brownek.pdf","original.jpg"]+[s for s,_ in CHECKS])}
    assert hashes['brownek.pdf']=='db532cf90b7daf1d42a5490197b172083e8b660c90b0209d57280224dd758da3'
    dest.mkdir(exist_ok=False)
    manifest.parent.mkdir(exist_ok=True,parents=True)
    img=upright(plates)
    pictures={k:show(img,k,plates) for k in range(15)}
    sheets={}
    for batch,role,cards in assign():
        folder=dest/batch
        if batch not in sheets:
            sheets[batch]={}
            folder.mkdir()
        items={}
        for key in cards:
            code=sha(f"fileB/{batch}/{role}/{key}".encode())[:12]
            name=folder/(code+".png")
            assert not name.exists()
            pictures[key].save(name)
            items[code]=dict(pin=key,sha256=sha(name.read_bytes()))
        text=directive(sorted(items),batch in SHORT).encode()
        (dest/(batch+"-"+role+".txt")).write_bytes(text)
        sheets[batch][role]=dict(items=items,prompt=sha(text))
    with manifest.open("x",encoding="utf8") as f:
        geo=[row(img,k)[1] for k in range(5)]
        json.dump(dict(hashes=hashes,geometry=geo,batches=sheets),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    make(*(Path(x) for x in sys.argv[1:]))
