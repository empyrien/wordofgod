"""Search 239 handwritten page images for repeated physical text blocks.
python3 -B plates.py BAB_PRV_09_SCAN_PDF OUT
Use pypdfium2 and NumPy. Save coordinates and scores only.
"""
from pathlib import Path
from itertools import combinations
from math import fsum
import sys,hashlib
import numpy as np
import pypdfium2 as pdf
from measure import write


def rect(a,h,w):
    q=np.pad(a.cumsum(0).cumsum(1),((1,0),(1,0)))
    return (q[h:,w:]+q[:-h,:-w])-(q[h:,:-w]+q[:-h,w:])


def locate(image):
    gray=np.asarray(image.convert('L'),dtype=np.float32)
    # A dark binding or a white margin contains little local variation.
    high=np.abs(gray[1:,1:]-gray[:-1,:-1])+np.abs(gray[1:,:-1]-gray[:-1,1:])
    valid=np.minimum(1.,rect((high>65).astype(np.int32),7,7)/24)
    # The ruled writing is about 214 x 450 points. Include both edges.
    q=rect(valid,442,207)
    y,x=np.unravel_index(np.argmax(q),q.shape)
    a=np.pad(1-gray/255,((14,17),(11,15)))[y:y+476,x:x+232]
    assert a.shape==(476,232)
    b=a.reshape(119,4,58,4).mean(axis=(1,3))
    return x,y,round(float(q.max()/(442*207)),6),b


def features(a):
    # Subtract each row mean and remove much of the effect of horizontal rules.
    a=a-a.mean(axis=2,keepdims=True)
    a=a-.5*(np.roll(a,1,2)+np.roll(a,-1,2))
    return a


def search(images,ry,rx):
    best=np.zeros((len(images),len(images)),np.float32)
    move=np.zeros(best.shape+(2,),np.int32)
    def norm(a):
        b=a.reshape(len(images),-1)
        return b/np.sqrt((b*b).sum(axis=1,keepdims=True)+1e-7)
    top=norm(images[:,ry:-ry,rx:-rx])
    for y in range(-ry,ry+1):
        for x in range(-rx,rx+1):
            shift=images[:,ry+y:images.shape[1]-ry+y,rx+x:images.shape[2]-rx+x]
            c=top@norm(shift).T
            select=c>best
            best[select]=c[select]
            move[select]=[y,x]
    rows=[]
    for i,j in combinations(range(len(images)),2):
        if best[i,j]<best[j,i]:i,j=j,i
        y,x=move[i,j]
        rows.append(dict(a=i+1,b=j+1,similarity=round(float(best[i,j]),6),
                         y=int(y),x=int(x)))
    return sorted(rows,key=lambda r:-r['similarity'])


def run(file,out):
    assert hashlib.sha256(file.read_bytes()).hexdigest()=='7181af296089f6d1c7ac1ab17c0b7655bafb831d10554a5b23ab28f29fc5bd9b'
    doc=pdf.PdfDocument(file)
    loc=[];images=[]
    for i in range(len(doc)):
        page=doc[i]
        image=page.render(scale=1).to_pil()
        x,y,z,a=locate(image)
        loc.append(dict(page=i+1,width=image.width,height=image.height,x=x,y=y,local=z))
        images.append(a)
    write(out/'red-scans.csv',loc)
    signal=features(np.stack(images))
    rows=search(signal,5,4)
    # The outer border often lines up on different pages. Repeat the
    # comparison on three separate thirds of the handwriting, excluding
    # the ruled frame. Allow small differences in scale and rotation.
    by_pair=sorted(tuple(sorted((r['a'],r['b']))) for r in rows)
    def compare(start,stop):
        cropped=signal[:,start-5:stop+5,6:-6]
        return {tuple(sorted((r['a'],r['b']))):r['similarity']
                for r in search(cropped,5,4)}
    third=[compare(k,k+33) for k in (10,43,76)]
    inner=[]
    for key in by_pair:
        u,v,w=[score[key] for score in third]
        inner.append(dict(a=key[0],b=key[1],top=u,mid=v,bottom=w,
                         least=min(u,v,w),mean=round(fsum((u,v,w))/3,6)))
    inner.sort(key=lambda r:-r['mean'])
    for j,r in enumerate(inner,1):
        r['place']=j
        if j<=6 or (r['a'],r['b']) in ((150,160),(13,14)):print('interior',r)
    write(out/'red-interior.csv',inner[:50])
    # Retain first 50 plus each page's best comparison. No library of images.
    seen=set()
    pairs=[]
    for rank,r in enumerate(rows,1):
        key={r['a'],r['b']}
        if rank<=50 or not key<=seen:
            pairs.append(dict(rank=rank,**r))
            seen.update(key)
        if rank<=6 or key in ({150,160},{13,14}):print(rank,r)
    write(out/'red-duplicates.csv',pairs)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
