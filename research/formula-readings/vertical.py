"""Colour screen for four aligned strips on a leaf. No OCR or language input.
python3 -B vertical.py SOURCE_DIR OUT pilot|validation|legacy|expanded|margins|compare
"""
from pathlib import Path
import csv,sys,hashlib
import numpy as np
from PIL import Image

U='https://figgy.princeton.edu/concern/scanned_resources/3975ef8a-d0af-4cfc-b3ce-d9018de5cfe4/manifest'
N={4:1560}
PILOT=[4,9,10]
CHECK=[2*i+j for i in (7,11,21,27,41,47,57,63)for j in (1,2)]
V=[31,32,51,71,91,111,131,141]
COLUMBIA=[5,15,25,35,55,75,95,115]


def jobs(arm):
    sets={'pilot':PILOT,'validation':V,'legacy':CHECK,'margins':CHECK,'expanded':PILOT+V}
    if arm in sets:
        for i in sets[arm]:
            yield '366Y',str(i//2 if i%2 else i//2-1)+('a'if i%2 else'b'),i,'eye-unwan-%s-%s.jpg'%(i,N.get(i,1780))
    if arm=='compare':
        for v in ('10382','10403'):
            for n in COLUMBIA+([135] if v=='10403'else[]):
                for j,z in enumerate('rv'):
                    f=2*n+4+j
                    yield v,str(n)+z,f,'%s_%04d_web.jpg'%(v,f)


def record(im,buffer=0):
    # Use fixed width and the dark-pixel quantiles to measure the page.
    im=im.convert('RGB').resize((1000,round(im.height*1000/im.width)),Image.Resampling.BICUBIC)
    r,g,b=np.asarray(im).astype(np.int16).transpose(2,0,1)
    y=int(.1*im.height)
    ink=(g<127)&(b<127)
    ink[:y]=ink[-y:]=False
    ink[:,:42]=ink[:,-42:]=False
    yy,xx=np.nonzero(ink)
    if len(xx)<5000:return None
    x0,x1=np.percentile(xx,[1,99]).astype(int)
    y0,y1=np.percentile(yy,[1.5,98.5]).astype(int)
    if x1-x0<200 or y1-y0<300:return None
    red=(r-g>=29)&(r-b>=44)&(g<169)&(r>=80)
    x0=max(0,x0-buffer);x1=min(1000,x1+buffer)
    area=red[y0:y1,x0:x1]
    bins=np.linspace(0,area.shape[1],33).astype(int)[:-1]
    blocks=np.array([np.add.reduceat(t.sum(0),bins)for t in np.array_split(area,16,axis=0)])
    return (x0,y0,x1,y1),int(ink[y0:y1,x0:x1].sum()),blocks


def screen(blocks):
    # Each horizontal band votes at most once per 3-bin window.
    spans=[]
    for low,high in ((0,5),(6,16),(17,26),(27,32)):
        def measure(i):
            values=blocks[:,i:i+3].sum(axis=1)
            return (int((values>=16).sum()),int(np.minimum(values,100).sum()),-i)
        cnt,_,neg=max(measure(i)for i in range(low,high-2))
        spans.append((-neg,cnt))
    hits=np.stack([blocks[:,i:i+3].sum(axis=1)>=16 for i,z in spans],axis=1)
    together=int((hits.sum(axis=1)>=3).sum())
    # The three unchosen gaps should include near-empty columns.
    gaps=[int(np.min((blocks[:,a+3:b]>=12).sum(axis=0)))if a+3<b else 16
              for (a,_),(b,_)in zip(spans,spans[1:])]
    return dict(columns=' '.join(str(i+1)for i,k in spans),
             bands=' '.join(str(k)for i,k in spans),
             lowest=min(k for i,k in spans),joint=together,
             valleys=' '.join(map(str,gaps)),worst=max(gaps),
             aligned=int(min(k for i,k in spans)>=11 and together>=12 and max(gaps)<=4))


def write(p,rows):
    with p.open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main(src,out,arm):
    rows=[];cells=[]
    for book,leaf,n,name in jobs(arm):
        d=src/name
        a={'book':book,'leaf':leaf,'index':n,'image':name}
        base=dict(sha256='',width=0,height=0,box='',dark=0,red=0,columns='',bands='',lowest='',joint='',valleys='',worst='',aligned='')
        if not d.exists():
            rows.append(dict(**a,state='missing',**base));continue
        base['sha256']=hashlib.sha256(d.read_bytes()).hexdigest()
        with Image.open(d)as im:
            base.update(width=im.width,height=im.height)
            val=record(im,44 if arm in ("compare","margins","expanded")else 0)
        if val is None:
            rows.append(dict(**a,state='no_box',**base));continue
        box,ink,blocks=val
        base.update(box=' '.join(map(str,box)),dark=ink,red=int(blocks.sum()))
        base.update(screen(blocks))
        state='undersized'if base['width']<700 else 'no_red' if base['red']<200 else 'evaluated'
        if state!='evaluated':base['aligned']=''
        for j,row in enumerate(blocks):
            cells.append(dict(book=book,leaf=leaf,band=j+1,**{'x%02d'%(i+1):v for i,v in enumerate(row)}))
        print(book,leaf,state,base['red'],base['bands'],base['joint'],base['valleys'],base['aligned'])
        rows.append(dict(**a,state=state,**base))
    write(out/('vertical-'+arm+'.csv'),rows)
    if cells:write(out/('vertical-'+arm+'-bands.csv'),cells)


if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
