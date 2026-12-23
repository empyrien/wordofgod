"""Twelve additional checks on old readings in four separate packets.

Use the same Python environment as the earlier five witness checks.
Keep photographs locally only. Rectangles are PDF points or JPEG pixels,
origin at top left. Rotation counterclockwise fixes vertical notes.
"""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from random import Random

import pypdfium2 as pdf
from PIL import Image


HERE = Path(__file__).resolve().parent
MISBAH = "https://mc.dlib.nyu.edu/files/books/princeton_aco004026/princeton_aco004026_lo.pdf"
SOURCES = {
    "misbah.pdf": (MISBAH,"24812d3fa1a2f73898ea780c7af03879051dcad6dc9f9769bc845226a5cf28a5"),
    "p190.jpg": ("https://iiif-cloud.princeton.edu/iiif/2/40%2F1b%2F64%2F401b64c124044f5da0d54ef4e666bedd%2Fintermediate_file/full/full/0/default.jpg","e1bd1a48134dff2c3f8ba1bab1a7a018afb6a82cdff18679832f866c94f30908"),
    "f590.jpg": ("https://www.bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-590.jpg","286592d7ef7e31672e84331909537c3ff3bf2753f62b77614f084e3f353fa0ad"),
    "a411.jpg": ("https://www.bayanic.com/lib/scan/sacred/Point/Asma/ASMA411.jpg","c5117328f942bde8092ec875b9e1f710deb87c832260a3a08718f4edcac5d843"),
    "mki43.pdf": ("http://bluefin.live/wp-content/uploads/2024/08/MKI-34-Ae-Arabi-4515.pdf","817103b60539dcbc2bd7e7b47bed3fdbc65dcb0e5d1ed94f24f202dc639d11e0")
}
# All windows fixed before transcription. No sharpening, tracing or cleanup.
WINDOWS = [
 ("L","misbah.pdf",254,(394,179,427,339),6,270,"6 note"),
 ("L","misbah.pdf",261,(171,146,226,274),6,270,"60 note"),
 ("L","a411.jpg",0,(425,143,793,349),3,0,"BB00003.1399"),
 ("M","misbah.pdf",265,(174,514,210,650),6,270,"94 note"),
 ("M","misbah.pdf",254,(40,676,435,826),2.6,0,"12 body"),
 ("M","p190.jpg",0,(883,1555,1740,1770),1,0,"BB00003.1399"),
 ("N","misbah.pdf",263,(185,732,218,833),7,90,"81 note"),
 ("N","misbah.pdf",255,(176,500,579,763),2.5,0,"18 to 19 body"),
 ("N","f590.jpg",0,(28,424,360,679),3,0,"BB00003.1399"),
 ("O","misbah.pdf",265,(187,162,235,303),6,270,"90 note"),
 ("O","mki43.pdf",62,(1340,1295,2180,1698),1.4,0,"BB00043.22"),
 ("O","misbah.pdf",258,(37,148,438,230),2.6,0,"37 close")
]


def make(src,rect,n,scale,angle,dest):
    if n:
        with pdf.PdfDocument(src) as pages:
            im=pages[n-1].render(scale=scale).to_pil().crop(tuple(round(x*scale) for x in rect))
    else:
        with Image.open(src) as frame:
            im=frame.crop(rect)
            if scale>1:
                im=im.resize((im.width*scale,im.height*scale),Image.Resampling.LANCZOS)
    if angle:
        im=im.rotate(angle,expand=True)
    clear=Image.new("RGB",im.size)
    clear.paste(im)
    clear.save(dest)


def digest(item):
    return sha256(item.read_bytes()).hexdigest()


def main(scans,out):
    for name,(url,expected) in SOURCES.items():
        assert digest(scans/name)==expected
    rng=Random(62317011)
    out.mkdir(parents=True,exist_ok=False)
    results=[]
    for code in "LMNO":
        items=[r for r in WINDOWS if r[0]==code]
        assert len(items)==3
        rng.shuffle(items)
        directory=out/code
        directory.mkdir()
        request=[(HERE/"line-instructions.txt").read_text(encoding="utf8").strip()]
        for i,(c,src,n,rect,scale,angle,label) in enumerate(items,1):
            key=f"{rng.getrandbits(36):09x}"
            path=directory/(key+".png")
            request.append(path.name)
            make(scans/src,rect,n,scale,angle,path)
            results.append((c,i,key,src,label,digest(path)))
        (out/(code+".txt")).write_text("\n".join(request)+"\n",encoding="utf8")
    assert len({x[2] for x in results})==len(WINDOWS)
    with (out/"additional-views.csv").open("w",encoding="utf8",newline="") as fp:
        writer=csv.writer(fp,lineterminator="\n")
        writer.writerow("session order id source passage sha256".split())
        writer.writerows(results)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    main(args.work,args.out)
