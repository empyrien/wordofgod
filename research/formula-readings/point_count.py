"""Count the printed marks, independently of the reading of the labels.
python3 -B point_count.py panj412.jpg OUT
"""
from pathlib import Path
from hashlib import sha256
from PIL import Image
import csv,sys

EXPECTED='74a6f97d7e92e35916f11d5465f9f62f64ee784df3511482fbc177ee00e1c4d3'
# Bounding rectangles measured by eye after seeing labels. Right and bottom excluded.
# Keep the complete space from the end of each category word to the next word.
FIELDS=[('units',330,510,389,519),('tens',177,510,298,519),
        ('hundreds',93,510,156,531),('thousands',41,510,68,519)]


def components(img,threshold,box,diag):
    l,t,r,b=box
    ink={(x,y) for y in range(t,b) for x in range(l,r) if img.getpixel((x,y))<threshold}
    groups=[]
    while ink:
        xy=ink.pop()
        queue=[xy]
        for x,y in queue:
            for dx in [-1,0,1]:
                for dy in [-1,0,1]:
                    if not diag and dx and dy:continue
                    if (x+dx,y+dy) in ink:
                        ink.remove((x+dx,y+dy))
                        queue.append((x+dx,y+dy))
        # A crop can include a corner of the next label. Test on the full image.
        outside=any(not(l<=x+dx<r and t<=y+dy<b) and img.getpixel((x+dx,y+dy))<threshold
                    for x,y in queue for dx in [-1,0,1] for dy in [-1,0,1]
                    if diag or not (dx and dy))
        xs,ys=zip(*queue)
        groups.append(dict(left=min(xs),top=min(ys),width=max(xs)-min(xs)+1,
                           height=max(ys)-min(ys)+1,pixels=len(xs),extends=int(outside),
                           touches=int(min(xs)==l or max(xs)==r-1 or min(ys)==t or max(ys)==b-1)))
    return sorted(groups,key=lambda c:(c['top']//3,-c['left']))


def run(path,out):
    assert sha256(path.read_bytes()).hexdigest()==EXPECTED
    img=Image.open(path).convert('L')
    assert img.size==(449,700)
    counts=[];detail=[]
    for cut in range(80,221,10):
        for diag in [False,True]:
            row=dict(threshold=cut,neighbors=8 if diag else 4)
            for name,*box in FIELDS:
                groups=components(img,cut,box,diag)
                row[name]=len(groups)
                row[name+'_at_edge']=sum(q['touches'] for q in groups)
                row[name+'_separate']=sum(not q['extends'] for q in groups)
                if cut==170 and diag:
                    detail.extend(dict(field=name,**q) for q in groups)
            counts.append(row)
            print(cut,row['neighbors'],[row[k[0]+'_separate'] for k in FIELDS],
                  sum(row[k[0]+'_at_edge'] for k in FIELDS))
    for label,rows in [('counts',counts),('marks',detail)]:
        with (out/('point-'+label+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
