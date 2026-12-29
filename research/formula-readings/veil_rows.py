"""Measure spaces inside the 19-line manuscript column. No OCR or retouching.
python3 -B veil_rows.py FOLDER_WITH_JPEGS OUT
Pillow and NumPy. Images are named eye-b3655-{107..121}.jpg.
"""
import hashlib
import sys
import csv
from pathlib import Path
from statistics import median
import numpy as np
from PIL import Image

ROOT="https://content.staatsbibliothek-berlin.de/dc/1737970457-{:04d}/full/full/0/default.jpg"


def save(path,rows):
    with path.open("w",newline="")as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def body(path,i):
    with Image.open(path)as src:
        a=np.asarray(src.convert('L'))
    h,w=a.shape
    # The page edges and facing gutter are dark. Exclude margins and later foliation.
    l,r=(round(.31*w),round(.93*w))if i%2 else (round(.06*w),round(.64*w))
    t,b=round(.195*h),round(.872*h)
    return a[t:b,l:r]<123,t,l,w,h


def peaks(mask,scan):
    ink=mask.sum(axis=1)
    strong=np.flatnonzero(ink>60)
    groups=[s for s in np.split(strong,np.flatnonzero(np.diff(strong)>11)+1) if len(s)>6]
    # The extremely short, left-set "then the days of ..." on 57v has
    # too little ink to produce a peak. Mark the row in situ, not a missing line.
    if scan==118:
        assert len(groups)==18
        mid=round((np.median(groups[14])+np.median(groups[15]))/2)
        groups.insert(15,np.arange(mid-20,mid+21))
    assert len(groups)==(8 if scan==121 else 19),scan
    return [(int(s[0]),int(s[-1]),int(s[np.argmax(ink[s])]))for s in groups]


def band(mask,peak,off,j):
    # 0 is the main measurement. 1 uses a thinner vertical window.
    # Find runs of uninked columns between two inked parts.
    left,last,base=peak
    a,b=((base-26,base+9)if j==0 else (base-18,base+5))
    hits=np.flatnonzero(mask[a:b].sum(0)>=3)
    spaces=[(int(u+1+off),int(v+off))for u,v in zip(hits,hits[1:]) if v>u+1]
    x,y=max(spaces,key=lambda p:p[1]-p[0],default=(0,0))
    return dict(left=int(hits[0]+off),right=int(hits[-1]+off),ink_span=int(hits[-1]-hits[0]+1),
                gap_x0=x,gap_x1_exclusive=y,gap=y-x),spaces


def main(folder,out):
    allrows=[];large=[];source=[]
    for i in range(107,122):
        path=folder/f'eye-b3655-{i}.jpg'
        z,t,l,w,h=body(path,i)
        pp=peaks(z,i)
        label=f"{(i-3)//2}{'r'if i%2 else 'v'}"
        source.append(dict(scan=i,folio=label,rows=len(pp),w=w,h=h,
                           sha256=hashlib.sha256(path.read_bytes()).hexdigest(),url=ROOT.format(i)))
        for j in range(2):
            texts=[band(z,p,l,j)for p in pp]
            wide=median(d["ink_span"]for d,_ in texts)
            for k,((d,spaces),(_,_,base))in enumerate(zip(texts,pp),1):
                key=dict(scan=i,folio=label,line=k,window=j,base_y=base+t)
                allrows.append(dict(**key,**d,width=wide,fraction=round(d['gap']/wide,5)))
                for x,y in spaces:
                    if 10*(y-x)>=wide:
                        large.append(dict(**key,gap_x0=x,gap_x1_exclusive=y,gap=y-x,
                                          width=wide,fraction=round((y-x)/wide,5)))
    save(out/'veil-images.csv',source)
    save(out/'veil-rows.csv',allrows)
    save(out/'veil-spaces.csv',large)
    for j in (0,1):
        hits=[d for d in large if d["window"]==j]
        print(j,len(allrows)//2,[sum(d["gap"]*10>=d["width"]*k for d in hits)for k in(1,2,3)])
        for r in sorted(hits,key=lambda r:-r['fraction'])[:10]:
            print(r["folio"],r["line"],r["fraction"],r['gap'],r["gap_x0"])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
