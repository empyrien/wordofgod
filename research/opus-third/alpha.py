"""Create two independent assignments of each word. Coordinates start at top left."""
import csv
import sys
from pathlib import Path
from PIL import Image
import pypdfium2 as pdf
from edges import digest

# Images retrieved without annotation. See attribute-sources.md.
SOURCE={
    "mki4515.pdf": "817103b60539dcbc2bd7e7b47bed3fdbc65dcb0e5d1ed94f24f202dc639d11e0",
    "inba58.pdf": "223e2827f25b8a48a5494ba8ea4a2ff7e2146bcfd5ca9ffac54cd92e5ddd7b71",
    "miscB106.jpg": "c91854c95e6628b30550c756e0fe29028063c3d3de0abb96716e4ff9397d148d",
    "miscB107.jpg": "84ed0753e7fd97926a6d91f855e455f299776b9bc1021a0325b12568f09fa67e",
    "miscB109.jpg": "10a7f42fe88bcea405116145817f2baf2481fbcca6aaca6848396a6b66ef7452",
    "miscB110.jpg": "f36d9c9889cd51e2ac6a40c886621b9a4c66be06d49b4d1abed3d0210acde6ab",
    "miscB111.jpg": "b7a8ca2eee9036c84df151e66546de6274ecac938b4578c3fa0fa4460b474b20",
    "miscB113.jpg": "83f46123f4c7ab5ee1548d5f347163ca39ea24189f3cacd0b053c05fa49ad749"
}
BOX={
    "BE2": [106,570,75,642,131],
    "BE3": [106,443,192,531,250],
    "BE5": [106,652,545,719,607],
    "BE9": [106,220,539,306,601],
    "BE10": [107,505,11,575,69],
    "BE27": [109,412,120,512,191],
    "BE28": [109,478,295,556,362],
    "BD1": [109,215,60,325,125],
    "BD3": [109,105,430,188,488],
    "BD9": [110,72,253,159,312],
    "BD10": [110,32,415,103,479],
    "BD11": [110,15,580,89,643],
    "BD18": [111,15,579,99,640],
    "BD27": [113,511,295,615,365],
    "BD28": [113,497,479,575,543],
    "IE2": [66,104,377,133,400],
    "IE3": [67,215,163,267,186],
    "IE5": [67,151,291,198,315],
    "IE9": [68,102,272,151,298],
    "IE10": [68,196,364,236,389],
    "IE17": [70,98,248,142,272],
    "IE27": [72,187,387,238,411],
    "IE28": [73,117,142,160,168],
    "ID2": [136,179,168,211,189],
    "ID3": [136,141,219,178,243],
    "ID9": [137,220,358,264,382],
    "ID10": [138,175,116,207,137],
    "ID17": [139,230,322,281,348],
    "ID27": [142,95,210,140,239],
    "ID28": [142,107,311,146,336],
    "A1": [37,1710,545,1910,710],
    "A2": [37,1395,847,1555,1035],
    "A3": [37,1717,1366,1967,1525],
    "A4": [37,249,281,503,446],
    "A5": [37,607,771,834,913],
    "A6": [37,256,1130,419,1295],
    "A7": [37,248,1482,434,1643],
    "A8": [38,1811,500,1998,673],
    "A9": [38,1561,860,1846,1024],
    "A10": [38,1703,1378,1961,1525],
    "A11": [38,214,285,364,455],
    "A12": [38,517,768,758,924],
    "A13": [38,795,1260,1050,1431],
    "A14": [39,1652,180,1877,339],
    "A15": [39,1429,523,1664,676],
    "A16": [39,1932,1002,2228,1148],
    "A17": [39,1664,1365,1922,1522],
    "A18": [39,754,414,1064,569],
    "A19": [39,453,766,716,910],
    "A20": [39,826,1260,1093,1420],
    "A21": [40,1693,193,1969,348],
    "A22": [40,1606,520,1751,598],
    "A23": [40,1531,872,1732,1027],
    "A24": [40,1387,1218,1570,1415],
    "A25": [40,237,198,350,377],
    "A26": [40,689,683,1030,843],
    "A27": [40,535,1023,801,1192],
    "A28": [40,326,1436,586,1570],
    "N3": [1,1568,999,1782,1166],
    "N8": [2,2003,218,2200,373],
    "N9": [2,1975,570,2199,709],
    "N12": [2,291,158,439,367],
    "N16": [3,1718,435,1925,589],
    "N18": [3,1662,1299,1880,1443],
    "N22": [3,684,1541,902,1676],
    "N26": [4,431,176,665,336],
    "N28": [4,480,1022,678,1175],
    "C1": [41,1385,890,1468,1024],
    "C2": [41,1618,1043,1763,1158],
    "C3": [41,1492,941,1597,1062],
    "C4": [41,1917,1179,2061,1297],
    "C5": [4,956,1540,1071,1654],
    "C6": [5,1762,785,1910,919],
    "C7": [41,1623,366,1725,509],
    "C8": [41,1704,1183,1857,1298],
}
PANELS=["maize","linden","rill","spar","cedar","olive","dune","poppy","pine","fern"]


def pairs():
    # Miscellaneous B, INBA 58, evening, daytime.
    for key in BOX:
        if key.startswith(('B','I')):
            yield key, PANELS[int(key.startswith("I"))], PANELS[2+int(key[1]=="D")]
    # For the last three by three, five overlaps per pair. Do not show both targets together.
    slots=[(a,b) for a in range(3) for b in range(3) for _ in range(5)]
    for name,cell in (("C1",(0,0)),("C2",(1,2))):
        slots.remove(cell)
        yield name, PANELS[4+cell[0]], PANELS[7+cell[1]]
    other=[k for k in BOX if k[0] in 'ANC' and k not in ('C1','C2')]
    assert len(other)==len(slots)==43
    for key,(a,b) in zip(sorted(other,key=lambda k:digest(('sheet6-'+k).encode())),slots):
        yield key, PANELS[4+a], PANELS[7+b]


def instructions(names):
    return f"""Transcribe the central handwritten Arabic-script word in each of fifteen independent details from public manuscripts. The edges sometimes include parts of adjacent words. Ignore those parts. Some letters or even a whole word may be written above the baseline. Use the marks and strokes as they stand even if the result is unfamiliar. Do not reconstruct a larger text or assume relationships between details. Return one primary reading per detail in Arabic script. Use … within a reading for unreadable letters and — for a completely unreadable word. Keep any alternatives separate. Briefly note in English any doubtful dots or letter forms. Use only Read in this directory on these exact files, once or more on each as needed. No other files, tools or references.
{chr(10).join(n+'.png' for n in names)}
Return only a TSV with actual tabs. One row per file. The id is the filename without .png. Use high, medium or low for confidence. Use — for an empty field. No tabs or newlines within cells. No code fences. The exact header is
id\ttext\tconfidence\talternatives\tnotes
"""


def crops(source):
    assert all(digest((source/key).read_bytes())==val for key,val in SOURCE.items())
    docs={f:pdf.PdfDocument(source/f) for f in SOURCE if f.endswith(".pdf")}
    last=None
    for key,(page,x,y,u,v) in BOX.items():
        fn=f"miscB{page}.jpg" if key[0]=='B' else "inba58.pdf" if key[0]=='I' else "mki4515.pdf"
        scale=6 if key[0]=='I' else 1
        size=5 if key[0]=='B' else 2 if key[0]=='I' else 3
        if last!=(fn,page):
            if fn in docs:
                picture=docs[fn][page-1].render(scale=scale).to_pil().convert("RGB")
            else:
                picture=Image.open(source/fn).convert("RGB")
            last=(fn,page)
        assert 0<=x<u<=picture.width/scale and 0<=y<v<=picture.height/scale,(fn,key)
        im=picture.crop((x*scale,y*scale,u*scale,v*scale))
        im=im.resize((im.width*size,im.height*size),Image.Resampling.LANCZOS)
        im.info.clear()
        yield key,(fn,page,x,y,u,v,scale,size),im


def write(source,root,out):
    assert not out.exists()
    root.mkdir(exist_ok=True)
    tasks=list(pairs())
    assert len(tasks)==len({t[0] for t in tasks})==75
    images={key:(box,im) for key,box,im in crops(source)}
    result=[]
    for name in PANELS:
        target=root/name
        target.mkdir()
        rows=[]
        for k,a,b in tasks:
            if name not in (a,b):
                continue
            box,im=images[k]
            label=digest(f"sheet7-{name}-{k}".encode())[:10]
            path=target/(label+'.png')
            im.save(path)
            rows.append([label,k,1 if a==name else 2,*box,digest(path.read_bytes())])
        rows.sort()
        assert len(rows)==len(set(t[0] for t in rows))==15
        assert sum(t[1] in ('C1','C2') for t in rows)<=1
        prompt=root/(name+'.txt')
        with prompt.open('x',encoding="utf-8") as f:
            f.write(instructions([t[0] for t in rows]))
        result.extend([name,digest(prompt.read_bytes()),*row] for row in rows)
    assert len(result)==150
    with out.open('x',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow("session prompt_sha256 id slot partition source page left top right bottom render enlarge sha256".split())
        w.writerows(result)


if __name__=='__main__':
    write(*(Path(x) for x in sys.argv[1:]))
