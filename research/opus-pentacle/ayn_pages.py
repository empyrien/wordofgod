"""Equal windows of handwriting in a shuffled order. See ayn-plan.md.

python3 -B ayn_pages.py PLATES NEW_DIR READINGS/sheet.json
"""
import sys,json,random
from pathlib import Path
from body_rows import sha,TYPES
from ink_pages import SOURCE,CHECKS

# 0 = p. 508. 100 = p. 514, line 10. Otherwise use position in the long series.
# Native raster coordinates, from the top left of each half of the spread.
CENTRES=[
    (0,508,482,140),
    (4,510,243,119),
    (10,510,318,308),
    (11,510,420,348),
    (12,510,191,347),
    (18,510,143,512),
    (29,511,118,141),
    (36,511,170,408),
    (58,512,409,392),
    (60,512,137,433),
    (63,512,360,568),
    (66,512,131,660),
    (67,512,172,708),
    (69,512,296,801),
    (96,514,288,257),
    (100,514,371,519),
]
TARGETS={11,60,100}
Q={0,12,36,67,69,96}
IDS=[r[0]for r in CENTRES]
CONTROL={v:("ق"if v in Q else"ع")for v in IDS if v not in TARGETS}
TEAM="ibis"


def patches(plates):
    import pypdfium2 as pdf
    assert sha((plates/SOURCE).read_bytes())==CHECKS[SOURCE]
    with pdf.PdfDocument(plates/SOURCE)as book:
        pages={}
        for j,p,x,y in CENTRES:
            if p not in pages:
                page=book[(p+1)//2-1]
                w,h=list(page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE]))[0].get_px_size()
                a=page.render(scale=w/page.get_width()).to_pil().convert("L")
                u=w//2 if p%2 else 0
                pages[p]=a.crop((u,0,u+w//2,a.height))
    return {j:pages[p].crop((x-14,y-20,x+15,y+21))for j,p,x,y in CENTRES}


def panel(group,raw):
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new("L",(4*266,2*396),255)
    f=ImageFont.load_default(size=19)
    for k,i in enumerate(group):
        v=raw[i].resize((232,328),Image.Resampling.NEAREST)
        a,b=(k%4)*266+17,(k//4)*396+36
        im.paste(v,(a,b))
        d=ImageDraw.Draw(im)
        d.text((a, b-27),str(k+1),font=f,fill=0)
        d.polygon([(a+110,b-14),(a+122,b-14),(a+116,b-4)],fill=0)
        d.polygon([(a+110,b+342),(a+122,b+342),(a+116,b+332)],fill=0)
    return im


def task(items):
    return """Read two contact sheets of Arabic manuscript details. Use Read exactly once per listed PNG. Do not use any other files, references, tools, or other readers.
"""+"\n".join("./"+k+".png" for k in sorted(items))+"""
Each sheet has eight boxes numbered 1 through 8. At the horizontal centre of each is part of a letter, indicated by the small triangles OUTSIDE the photograph. Identify the medial letter at the centre, ignoring the rest of the word. The particular choices are ع (ayn), ق (qaf) or ? (cannot tell). Do not assume a frequency or a distribution. Attend to shape and connection as well as dots and keep uncertainty.
Respond in the file order above as plain tab-separated values with two rows and the exact header below. No fences or commentary. Use the filename without .png in id. For text use exactly eight characters with no spaces, one letter ع or ق or ? for each numbered panel in ascending order. For confidence use high, medium, or low for that sheet. For alternatives use exactly eight symbols without spaces, D for visible dots plausibly belonging to that letter, N for none, ? for uncertain. For notes give any brief reservations with panel numbers. No other lines or tabs.
id\ttext\tconfidence\talternatives\tnotes
"""


def assign(j):
    seq=IDS.copy()
    random.Random(5140860+j).shuffle(seq)
    return {sha(f"angle/{j}/{k}".encode())[:12]:seq[k*8:(k+1)*8] for k in range(2)}


def make(plates,dest,manifest):
    raw=patches(plates)
    folder=dest/TEAM
    dest.mkdir()
    folder.mkdir()
    batch={}
    for j,tag in enumerate(TYPES):
        role="scribe-"+tag
        items={}
        for code,group in assign(j).items():
            f=folder/(code+".png")
            panel(group,raw).save(f)
            items[code]=dict(pin=group,sha256=sha(f.read_bytes()))
        message=task(items).encode()
        (dest/(TEAM+"-"+role+".txt")).write_bytes(message)
        batch[role]=dict(items=items,prompt=sha(message))
    manifest.parent.mkdir(exist_ok=True)
    with manifest.open("x",encoding="utf8")as f:
        json.dump(dict(batches={TEAM:batch},inputs=CHECKS),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    make(*(Path(x)for x in sys.argv[1:]))
