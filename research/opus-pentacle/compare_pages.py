"""Are two reproductions of the same passage the same handwritten page?
Run with numpy and Pillow, passing the image folder and a new CSV filename.
No manually chosen correspondences inside the text. See princeton-plan.md.
"""
from pathlib import Path
import csv,sys
import numpy as np
from PIL import Image
from body_rows import sha
import strokes as s
import princeton_pages as p


def register(path,checksum,box):
    assert sha(path.read_bytes())==checksum
    with Image.open(path) as original:
        w,h=original.size
        image=original.convert("L").crop(tuple(round(x*y) for x,y in zip(box,(w,h,w,h))))
    # Normalize the main ink rectangle. Percentiles reduce the effect of stray marks.
    image.thumbnail((360,730))
    y,x=(np.asarray(image)<141).nonzero()
    r,t=np.percentile(y,(3,97))
    l,b=np.percentile(x,(1,99))
    area=image.crop((round(l),round(r),round(b)+1,round(t)+1))
    return 1.-np.asarray(area.resize((272,544),Image.Resampling.LANCZOS),dtype=np.float32)/255.


def sums(a,h,w):
    integral=np.pad(a.astype(float).cumsum(0).cumsum(1),((1,0),(1,0)))
    return integral[h:,w:]+integral[:-h,:-w]-integral[h:,:-w]-integral[:-h,w:]


def best(a,b):
    a=a-a.mean()
    h,w=a.shape
    avg=sums(b,h,w)
    spread=np.maximum(sums(b*b,h,w)-avg*avg/(h*w),0.)
    views=np.lib.stride_tricks.sliding_window_view(b,(h,w))
    num=np.einsum("ijkl,kl->ij",views,a)
    return float(np.max(num/np.sqrt((a*a).sum()*spread+1e-12)))


def scores(a,b):
    # Thirty-two disjoint 50 by 56 tiles. Search at most 18 horizontally and 28 vertically.
    # The same maximization is applied to all different-page comparisons.
    for y in range(34,511,68):
        for x in range(34,260,68):
            yield best(a[y-28:y+28,x-25:x+25],
                       b[max(0,y-56):y+56,max(0,x-43):x+43])


def main(root,dest):
    books=[register(root/f,h,(0,0,1,1)) for f,h in zip(s.CHECKS[1:],s.DIGESTS[1:])]
    comps=[register(root/p.CHECKS[0],p.DIGESTS[0],(.52,.115,.87,.95))]
    comps.extend(register(root/f,h,box)for f,h,box in zip(p.CHECKS,p.DIGESTS,p.BOXES))
    with dest.open("x",encoding="utf8",newline="") as out:
        writer=csv.writer(out,lineterminator="\n")
        writer.writerow(["bay","opening","tiles","median","min","max"]+["tile"+str(i+1)for i in range(32)])
        for i,a in enumerate(books,151):
            for tag,b in zip(("09-80R","09-80L","09-81R","40-162L","40-163R"),comps):
                vals=list(scores(a,b))
                assert len(vals)==32 and all(0<=q<=1.0001 for q in vals)
                writer.writerow([i,tag,len(vals)]+[f"{x:.5f}"for x in (np.median(vals),min(vals),max(vals),*vals)])


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
