"""Return to explicit instructions and the comparison to the human form.
Original public IIIF images. Crops use native pixels. See princeton-returns-plan.md.
"""
from pathlib import Path
import sys,json
from body_rows import display,frame,sha,TYPES
from plate_pages import request

LEAVES=[
    (3,136,"e84eaecffff3485eb684829a228c36cf","5aba730cac8d583244c5c387086ddc633c680d098465adabfd1189e30cd9b5aa",(219,153,1163,1560)),
    (3,137,"0260b3dfa1424a5f8fc3740c4ce4f107","790db24d85227a5ab2862c6d8ce8c2f02510fc9f0345c5e9da0879bad7bd5ba8",(1232,100,2080,943)),
    (2,162,"bf93ca3ef40c4c71b87725dc0e9c8b8f","c5f2c162cc6ef3d5d620d4613f7523dea64a82a7e818e229bb860b4842aa8ed8",(151,154,1078,1601)),
    (3,249,"47c75c6cae4e4e5589157cb5e1bfc36b","974b3424cc6e6fe63c0ddce0922e57f3428f3fa3ef66c95ad4ab376ed7aaf908",(1109,414,1980,1681)),
]
CHECKS=[f"pst{v}_{n}w0.jpg" for v,n,*_ in LEAVES]
DIGESTS=[s for _,_,_,s,_ in LEAVES]


def urls():
    for file,(_,_,k,_,_) in zip(CHECKS,LEAVES):
        key="%2F".join([k[0:2],k[2:4],k[4:6],k,"intermediate_file"])
        yield file,"https://iiif-cloud.princeton.edu/iiif/2/"+key+"/full/full/0/default.jpg"


def assignment():
    for n in range(16):
        group=("coral","tide")[n//8]
        item=n%4
        yield group,"scribe-"+TYPES[n%8],item,6+(n//4+item)%3


def cardset(plates):
    from PIL import Image
    cards={}
    for i,(name,h) in enumerate(zip(CHECKS,DIGESTS)):
        src=plates/name
        assert sha(src.read_bytes())==h
        with Image.open(src) as parent:
            im=parent.convert("RGB").crop(LEAVES[i][-1])
            w,z=im.size
            cards[i]=im.resize((2*w,2*z),Image.Resampling.NEAREST)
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
            code=sha(f"shells/{batch}/{role}/{i}".encode())[:12]
            dst=folder/(code+".png")
            cards[i].save(dst)
            items[code]=dict(pin=i,sha256=sha(dst.read_bytes()))
        task=request(items).replace("Do not complete from memory.", "A page cut short at the bottom counts as a whole page. For any names of letters, record in notes the points you actually see on ambiguous characters, even if you can supply the name. Never infer from a familiar sequence. Do not complete from memory.").encode("utf8")
        (dest/(batch+"-"+role+".txt")).write_bytes(task)
        rows.setdefault(batch,{})[role]=dict(items=items,prompt=sha(task))
    manifest.parent.mkdir(exist_ok=True)
    with manifest.open("x",encoding="utf8") as f:
        json.dump(dict(batches=rows,inputs=dict(zip(CHECKS,DIGESTS))),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    make(*(Path(x) for x in sys.argv[1:]))
