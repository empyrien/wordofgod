"""Images for reading-copies-plan.md.
Run with PLATES, NEW_ROOT, NEW_MANIFEST. Only the manifest goes to Git.
Below: source, zoom, magnification, list of (page, outer pixel box,
smaller box relative to top left of that crop). Use 0 for a single image.
Only join two successive parts separated by a blank strip at a page turn.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys
from PIL import Image
import pypdfium2 as pdf

CASES={
 "BH05635":("inba19.pdf",7.55,2,[(201,[76,204,649,470],[0,153,573,248])]),
 "BH02266":("inba15.pdf",8,2,[(143,[168,354,688,665],[0,92,520,210])]),
 "BH04648":("alib18.pdf",2.2,2,[(227,[101,884,690,1134],[0,100,589,210]),
                                 (228,[768,98,1465,347],[0,23,697,141])]),
 "BH00014":("inba15.pdf",8,2,[(46,[765,251,1287,557],[0,93,522,251])]),
 "BH02807":("lh1p126.gif",1,2,[(0,[0,436,511,696],[0,106,511,187])]),
 "BH06922":("sfi21.pdf",2.45,1,[(14,[261,508,1227,764],[0,75,966,170])]),
 "BB00100":("pr3c186.jpg",1,2,[(0,[1460,955,2214,1311],[0,119,754,236])]),
 "BB00156":("pr2c148.jpg",1,2,[(0,[1165,1119,1930,1446],[0,126,765,231])]),
 "BB00687":("pr2c147.jpg",1,2,[(0,[1170,1310,1907,1602],[0,159,737,289])]),
 "BB00449":("pr3c80.jpg",1,2,[(0,[535,914,1248,1254],[0,121,713,240])]),
 "BB00453":("pr3c80.jpg",1,2,[(0,[1258,1276,2010,1610],[0,186,752,300])]),
 "BB00011":("pr3c22.jpg",1,2,[(0,[1271,1312,2003,1523],[0,127,732,202])]),
}
BATCHES=["larch","saffron","cypress"]
TYPES="silt salt leaf loam mica clay shale moss".split()


def digest(b):
    return sha256(b).hexdigest()


def render(paper,tag,small):
    file,scale,k,views=CASES[tag]
    parts=[]
    for page,outer,inner in views:
        if page:
            with pdf.PdfDocument(paper/file) as doc:
                image=doc[page-1].render(scale=scale).to_pil().convert("RGB")
        else:
            image=Image.open(paper/file).convert("RGB")
        assert outer[2]<=image.width and outer[3]<=image.height
        im=image.crop(outer)
        assert inner[2]<=im.width and inner[3]<=im.height
        if small:
            im=im.crop(inner)
        parts.append(im)
    if len(parts)>1:
        im=Image.new("RGB",(max(x.width for x in parts),sum(x.height for x in parts)+26),"white")
        im.paste(parts[0],(0,0))
        im.paste(parts[1],(0,parts[0].height+26))
    return im.resize((im.width*k,im.height*k),Image.Resampling.NEAREST)


def text(ids):
    return """Transcribe both separate public Arabic-script details faithfully. You have no source context. Each shows one or more lines. A wide white gap means the page turns. Read the upper part first. Do not copy partial traces of writing from lines above or below the strip. Preserve the words in the order shown. Do not supply words from memory, repair the wording or add unseen letters. Give a single best reading. Mark a missing edge with … and any unreadable word with —. State other possible readings separately and note any unclear letter or dots briefly in English. Use — for no alternatives or no notes.
Your only available tool is Read. Use Read once on each specified PNG in your current directory, and nothing else. Do not delegate or consult other material.
"""+"\n".join(k+".png" for k in ids)+"""
Return only tab-separated text, a header then one row per picture in the given order. No code fences. Use the filename without .png as id. Confidence is low, medium or high. Keep cells on one line with no tabs inside them.
id\ttext\tconfidence\talternatives\tnotes
"""


def assign():
    first,second=list(CASES)[:6],list(CASES)[6:]
    tally=Counter()
    for i in range(24):
        rep,ix=divmod(i,6)
        subset=[(first[ix],bool(rep%2)),(second[(ix+rep+1)%6],not bool(rep%2))]
        tally.update(subset)
        yield BATCHES[i//8],"scribe-"+TYPES[i%8],subset
    assert len(tally)==24 and set(tally.values())=={2}


def main(plates,dest,manifest):
    sums={file:digest((plates/file).read_bytes()) for file,*_ in CASES.values()}
    out={}
    dest.mkdir(exist_ok=False)
    for batch,role,values in assign():
        path=dest/batch
        if batch not in out:
            out[batch]={}
            path.mkdir()
        items={}
        for pin,small in values:
            ident=digest(("junction-ink-1/"+batch+"/"+role+"/"+pin).encode())[:12]
            p=path/(ident+".png")
            assert not p.exists()
            render(plates,pin,small).save(p)
            items[ident]=dict(pin=pin,narrow=small,sha256=digest(p.read_bytes()))
        ids=sorted(items)
        prompt=text(ids).encode()
        (dest/(batch+"-"+role+".txt")).write_bytes(prompt)
        out[batch][role]=dict(items=items,prompt=digest(prompt))
    with manifest.open("x",encoding="utf-8") as f:
        json.dump(dict(hashes=sums,layout=CASES,batches=out),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
