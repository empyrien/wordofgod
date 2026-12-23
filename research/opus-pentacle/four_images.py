"""Small windows containing the second set of heads. See letter-variants-plan.md."""
from pathlib import Path
import json,sys
from body_rows import display,frame,sha,TYPES
from plate_pages import request

CHECKS={"pr3c87.jpg":"88dfca5612699e5fcb2053fe08a8dc8ac8c29d2a26d61a531c7f7c1832d2ad79",
        "pr13leaf73.jpg":"aafbf5b1615f4c6a00f7f5ea74df2c68cb11b4f06a7d834ddccffba74db937a5",
        "taba83.jpg":"8bea478875c4be78df6a8d38116af0792c8970709b75a685dce6ff6d45acbdc8",
        "taba84.jpg":"c7371eb8c73c792c4958f24470c6868fbe64080d23df579d4d482de3e4fec08a",
        "qism13.jpg":"56b4fb2dfa2b796d558272a044462b6e16184452c38cb67fb3ecec3fa16eea16"}


def assignment():
    for i in range(16):
        yield ("pearl","garnet")[i//8],"scribe-"+TYPES[i%8],i%4,6+(i//4+i%4)%3


def make(plates,dest,manifest):
    from PIL import Image
    for k,v in CHECKS.items():
        assert sha((plates/k).read_bytes())==v
    def crop(k,b,factor):
        im=Image.open(plates/list(CHECKS)[k]).convert("RGB").crop(b)
        return im.resize((round(factor*im.width),round(factor*im.height)),Image.Resampling.NEAREST)
    cards={0:crop(0,(468,525,1276,992),2),
           1:crop(1,(1240,450,2280,1740),1.36),
           3:crop(4,(0,331,600,634),3)}
    a=crop(2,(0,450,377,750),4)
    b=crop(3,(0,0,387,105),4)
    cards[2]=Image.new("RGB",(b.width,a.height+24+b.height),"white")
    cards[2].paste(a,(0,0))
    cards[2].paste(b,(0,a.height+24))
    for i in range(6,9):
        cards[i]=display(frame(plates,i),i)
    batches={}
    dest.mkdir()
    for batch,role,j,cal in assignment():
        folder=dest/batch
        folder.mkdir(exist_ok=True)
        items={}
        for i in [j,cal]:
            code=sha(f"letter/{batch}/{role}/{i}".encode())[:12]
            f=folder/(code+".png")
            cards[i].save(f)
            items[code]=dict(pin=i,sha256=sha(f.read_bytes()))
        task=request(items).replace("For a whole page keep","For a whole page or any multi-line excerpt (including sections separated by white space) keep").encode()
        (dest/(batch+"-"+role+".txt")).write_bytes(task)
        batches.setdefault(batch,{})[role]=dict(items=items,prompt=sha(task))
    manifest.parent.mkdir(exist_ok=True)
    with manifest.open("x",encoding="utf8")as f:
        json.dump(dict(batches=batches,inputs=CHECKS),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    make(*(Path(x)for x in sys.argv[1:]))
