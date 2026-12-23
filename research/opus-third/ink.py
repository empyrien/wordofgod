"""Masked word and line details for ink-plan.md. No scans in repository.
Run with PLATES (the source folder), DEST and NEW_MANIFEST as paths.
"""
import csv
from hashlib import sha256
from pathlib import Path
import sys
from PIL import Image
import pypdfium2 as pdf

# page number, scale used for PDF render, half-open pixel box, nearest-neighbour magnification
LAYOUT = {
 "word": ("athar054.gif",None,1,(306,170,386,236),7),
 "line": ("athar054.gif",None,1,(201,165,463,240),4),
 "full": ("athar054.gif",None,1,(50,11,579,242),2),
 "part": ("athar052.gif",None,1,(32,1016,586,1088),2),
 "later": ("athar052.gif",None,1,(29,1082,579,1168),2),
 "affirm": ("athar053.gif",None,1,(38,85,571,161),2),
 "pray": ("pray099.jpg",None,1,(81,439,549,484),2),
 "ayat": ("ayat169.gif",None,1,(24,706,507,750),2),
 "appendix": ("sunK.pdf",279,2,(80,241,804,304),1),
 "pr2": ("pr2c179full.jpg",None,1,(1197,566,1892,749),1),
 "pr3": ("pr3c62full.jpg",None,1,(562,374,1278,486),1),
 "mki": ("mki4499.pdf",19,1,(1675,704,2710,1103),1),
 "raised": ("inba38.pdf",215,8,(238,643,776,810),1),
 "noun": ("ber1237c24.jpg",None,1,(224,1945,1364,2260),1),
}
SHEETS = {
 "maple": "word part later pray pr2 raised",
 "briar": "word later affirm ayat pr3 noun",
 "holly": "line part affirm appendix mki raised",
 "acorn": "line later part ayat pr2 noun",
 "petal": "full affirm later pray pr3 raised",
 "rowan": "full part affirm appendix mki noun",
}


def digest(data):
    return sha256(data).hexdigest()


def prompt(ids):
    return """Transcribe public Arabic-script document details independently, entirely from the visible ink. There is no intended order. Some are a short written group, others several words or lines. Transcribe the main line(s) in the centre, ignoring cut-off traces from lines outside. Do not silently correct the script or add letters not visible. Keep the spelling you see. If a word is cut off mark the missing part with …. If illegible write —. Give only a single best reading in the text field. Put other candidates in alternatives. In notes describe dot placement or any source of uncertainty briefly in English. Use — for no note or no alternatives. Use high, medium or low for confidence.
Use only Read to inspect each of these PNG files from your current directory. Do not consult other files, tools or reference texts.
"""+"\n".join(t+".png" for t in ids)+"""
Return tab-separated rows with no code fence, prose or line breaks within cells. One row per file in the order given. Use only the filename stem for id. Give this exact header:
id\ttext\tconfidence\talternatives\tnotes
"""


def render(plates,tag):
    file,page,scale,box,k=LAYOUT[tag]
    path=plates/file
    if page:
        with pdf.PdfDocument(path) as doc:
            image=doc[page-1].render(scale=scale).to_pil().convert('RGB')
    else:
        image=Image.open(path).convert("RGB")
    x,y,w,h=box
    assert 0<=x<w<=image.width and 0<=y<h<=image.height
    im=image.crop(box)
    return im.resize((im.width*k,im.height*k),Image.Resampling.NEAREST)


def run(plates,dest,manifest):
    records=[]
    sums={name:digest((plates/name).read_bytes()) for name,_,_,_,_ in LAYOUT.values()}
    for label,contents in SHEETS.items():
        directory=dest/label
        directory.mkdir(exist_ok=False)
        keyed={digest(("ink-pair-1/"+label+"/"+k).encode())[:10]:k for k in contents.split()}
        assert len(keyed)==6
        text=prompt(sorted(keyed)).encode()
        with (dest/(label+".txt")).open('xb') as f:
            f.write(text)
        for name,k in sorted(keyed.items()):
            im=render(plates,k)
            file=directory/(name+".png")
            im.save(file)
            src,page,scale,box,mag=LAYOUT[k]
            records.append([label,digest(text),name,k,src,page,scale,*box,mag,sums[src],digest(file.read_bytes())])
    with manifest.open("x",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow("session prompt_sha256 id slot source page scale x0 y0 x1 y1 magnify source_sha256 sha256".split())
        w.writerows(records)


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
