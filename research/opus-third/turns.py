"""Read the marginalia in their own orientation. Make anonymous details for two new sessions."""
from pathlib import Path
import csv, sys
from edges import digest,SOURCE
import pypdfium2 as pdf


def sample(book,box,interval,s=4):
    n,ang,l,t,r,b=box[:6]
    # Select the oriented field in the same PDF coordinate system as the initial frames.
    x,y=(l+r)/2,(t+b)/2
    center={0:y,90:x,135:x-y,180:-y,225:-x-y,270:-x,315:y-x}[ang]
    d=1 if ang%90==0 else 2**.5
    i,j=interval
    orig=book[n+1].render(scale=s).to_pil()
    im=orig.crop((l*s,t*s,r*s,b*s)).rotate(-ang,expand=True,fillcolor='white')
    y0=round(im.height/2+(i-center)*s/d); y1=round(im.height/2+(j-center)*s/d)
    if ang in (0,90,180,270):
        y0,y1=0,im.height
    if ang in (135,225,315):
        xx=im.width/2+((i+j)/2-center)*s/d
    else:
        xx=im.width/2
    width=round(190*s)
    x0=max(0,round(xx-width/2)); x1=min(im.width,round(xx+width/2))
    return im.crop((x0,max(0,y0),x1,min(im.height,y1)))

# [handwritten page, clockwise correction, left, upper, right, lower, oriented boundaries]
WINDOWS=[
    [89,135,566,129,662,891,[-240,-140,-40,60,152,250,349,441]],
    [89,180,542,82,665,168,[-180,-80]],
    [89,225,169,71,563,173,[-672,-549,-436,-308]],
    [89,270,139,66,202,205,[-202,-139]],
    [90,270,478,92,570,224,[-570,-478]],
    [90,225,49,100,545,207,[-676,-565,-455,-338,-241]],
    [90,270,32,100,91,228,[-100,-32]],
    [90,0,32,211,145,279,[211,279]],
    [90,315,35,263,132,922,[190,290,390,505,620,745,858]],
]
DUPLICATES=(4,5,16,17,24)


def instructions(names):
    return f"""Please read fifteen small handwritten Arabic-script details from a public historical manuscript. Some of this is extremely faint. Read what you see, leaving breaks as …, rather than completing words from memory or repairing the language. The orientation has been adjusted for reading. Read from right to left, and from the upper line to the lower when two are visible. Put a slash between lines in one cell. Give your best single reading in Arabic script. Do not infer a sequence between pictures and do not try to supply unshown text.
Use only Read on each of these exact PNGs in this directory. No other files, tools or references.
{chr(10).join(n+'.png' for n in names)}
Answer only with a tab-separated table. One row per file. Actual tabs. The id is the filename without .png. Use high, medium or low for confidence. Alternatives are separate from your primary reading. In notes briefly identify any uncertainties in English. Use — for fully illegible text or for empty fields. No tabs within cells, no newlines within cells, no code fences. The exact header is
id\ttext\tconfidence\talternatives\tnotes
"""


def details(book):
    number=0
    for w in WINDOWS:
        for lo,hi in zip(w[-1],w[-1][1:]):
            number+=1
            yield number,(w[0],w[1],lo,hi),sample(book,w,(lo,hi))
    assert number==25


def write(source,root,out):
    assert digest(source.read_bytes())==SOURCE
    images=list(details(pdf.PdfDocument(source)))
    free=sorted((i for i,_,_ in images if i not in DUPLICATES),key=lambda j:digest(f"poem-{j}".encode()))
    assert len(free)==20
    result=[]
    for k,name in enumerate(['copper','reed']):
        target=root/name
        target.mkdir()
        rows=[]
        for j,coordinates,im in images:
            if j in DUPLICATES or j in free[k::2]:
                label=digest(f"point2-{name}-{j}".encode())[:10]
                path=target/(label+'.png')
                im.save(path)
                rows.append([label,j,*coordinates,digest(path.read_bytes())])
        rows.sort()
        assert len(rows)==15
        prompt=root/(name+'.txt')
        prompt.write_text(instructions([row[0] for row in rows]),encoding='utf-8')
        result.extend([name,digest(prompt.read_bytes()),*row] for row in rows)
    with out.open('x',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow("session prompt_sha256 id slot page clockwise lower upper sha256".split())
        w.writerows(result)


if __name__=='__main__':
    write(*(Path(x) for x in sys.argv[1:]))
