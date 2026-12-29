"""Measure handwritten lines with a short centred formula.
python3 -B folio.py BAB_PRV_09_SCAN_PDF OUT
Page 1 has an unruled opening panel and is entered separately.
"""
import csv
import sys
from pathlib import Path
import numpy as np
import pypdfium2 as pdf
from measure import write


def rulings(a,x,y):
    # Local fit of all eighteen horizontal rules. Fit left and right
    # almost independently to allow for the page sloping in the frame.
    profile=a[:,x+26:x+175].mean(axis=1)
    occupied=np.flatnonzero(profile[max(y-46,0):y+480]>.06)+max(y-46,0)
    start=occupied[0]
    gaps=np.flatnonzero((np.diff(occupied)>10)&(occupied[:-1]<y+5))
    if len(gaps):start=occupied[gaps[-1]+1]
    high=start+227
    def find(x1,x2,prior=None):
        q=a[:,x+x1:x+x2].mean(axis=1)
        b=np.arange(high-13,high+14,.25)
        if prior is not None:b=b[abs(b-prior[0])<=6]
        t=np.arange(25.6,27.75,.025)
        if prior is not None:t=t[abs(t-prior[1])<=.35]
        z=b[:,None,None]+t[None,:,None]*np.arange(-8.5,9)
        r=np.clip(z.round().astype(int),0,len(q)-1)
        # The left and right edges of a heading are often blank. Assign
        # more weight to a long ruled line than to dense script.
        score=(np.maximum(0,q[r]-.275)**1.5).mean(axis=2)
        score-=.002*abs((b[:,None]-8.5*t[None,:])-start-2)
        i,j=np.unravel_index(score.argmax(),score.shape)
        return [b[i],t[j],score[i,j]]
    base=find(15,192)
    l=find(10,80,base);r=find(127,197,base)
    return l,r


def rows(page,x,y,k):
    a=1-np.asarray(page.render(scale=1).to_pil().convert('L'),dtype=np.float32)/255
    left,right=rulings(a,x,y)
    pos=np.arange(10,197)
    slope=(pos-45)/117
    def row(t):
        yl=left[0]+left[1]*t
        yr=right[0]+right[1]*t
        return yl+slope*(yr-yl)
    for j in range(17):
        yc=row(j-8)
        ii=np.clip(yc.round().astype(int)[None,:]+np.arange(-10,11)[:,None],0,len(a)-1)
        b=a[ii,x+pos]
        c=float(b[:,49:-49].mean())
        l,r=[float(min(g[t:t+13].mean() for t in range(9)))
             for g in (b[:,7:39],b[:,-39:-7])]
        yield dict(ms=k,row=j+1,y=int(round(yc.mean())),left=round(l,4),
                   centre=round(c,4),right=round(r,4),fit=round(min(left[2],right[2]),4),
                   short=int(max(l,r)<.04 and c>.034))


def corrected(items,out):
    # Candidate rows above are computed from the frame, and are deliberately
    # kept separate from this manually checked index. Numbers are counted from
    # the first ruled line INCLUDING the headings. The first image instead
    # counts from the top basmala beneath the empty opening panel.
    raw={(r['ms'],r['row'])for r in items if r['short']}
    small=raw.copy()
    # The even scan 14 shows a second image of 13. Do not recount its text.
    # Image 15 line 2 has a prominent dark mark in the left half of its heading.
    small-={(14,10),(14,17),(50,3),(108,3),(128,1),(186,2),(222,3),(222,4),(224,2),(238,8)}
    small|={(15,2),(62,15),(66,16)}
    # Some frames were first centred one ruling above or below the page,
    # especially where the first or the last row was itself a heading.
    small-={(47,1),(47,7),(47,16),(48,5),(48,14),(58,7),(58,14),(94,10),(94,16),
            (172,8),(172,14),(172,17),(192,9),(192,17),(214,9),(214,17)}
    small|={(47,6),(47,15),(48,6),(48,15),(58,1),(58,8),(58,15),(82,12),(94,1),(94,11),
            (132,13),(172,1),(172,9),(172,15),(192,1),(192,10),(214,1),(214,10),(229,7)}
    # A missing page between 13 and 15 holds the body of 24 and the heading of
    # 25. There is no way to read that heading in the scans. The extra heading
    # on image 185 is outside the frame. Use neither as a main-text row.
    small.update([(1,1),(1,11)])
    assert len(small)==458
    here=dict(zip([i for i in range(1,461) if i not in (25,359)],sorted(small),strict=True))
    for j,loc in {23:(13,10),24:(13,17),26:(15,2),31:(17,11),58:(32,13),94:(51,5),
                  134:(70,1),193:(102,9),242:(128,2),279:(147,17),284:(150,4),
                  304:(160,4),358:(185,5),360:(185,15),365:(188,8),
                  426:(221,16),460:(239,15)}.items():
        assert loc==here[j]
    blanks={41:6,193:5,365:5,403:5}
    bodies=list(csv.DictReader((out/'red-index.csv').open()))
    delta=[dict(scan=m,row=t,raw=int((m,t)in raw),accepted=int((m,t)in small))
           for m,t in sorted(raw^small)]
    write(out/'red-corrections.csv',delta)
    result=[]
    for j,r in enumerate(bodies,1):
        m,t=here.get(j,('',''))
        physical='main'
        span=ink=''
        if j==25:
            physical='missing heading and first part'
        elif j==359:
            m=185
            physical='right margin'
        elif j==24:
            physical='heading only here'
        else:
            nextpage,nextline=here.get(360 if j==358 else j+1,(239,18))
            per_page=11 if m==1 else 17
            span=(nextpage-m)*17+nextline-t-1-(17-per_page if nextpage>m else 0)
            ink=span-blanks.get(j,0)
            assert ink>0
        result.append(dict(red=j,print=r['pdf'],scan=m,line=t,where=physical,span=span,
             blank=blanks.get(j,0),body_rows=ink,letters=r['letters'],
             letters_per_row=round(int(r['letters'])/ink,2) if ink else ''))
    write(out/'red-places.csv',result)


def run(file,out):
    doc=pdf.PdfDocument(file)
    loc=list(csv.DictReader((out/'red-scans.csv').open()))
    items=[r for k,group in enumerate(loc,1) if k>1 for r in rows(doc[k-1],int(group['x']),int(group['y']),k)]
    write(out/'red-lines.csv',items)
    corrected(items,out)
    print(len(items),sum(i['short'] for i in items))
    for g in range(2,240,20):
        print(g,' '.join(','.join(str(u['row']) for u in items if u['ms']==n and u['short'])or '-' for n in range(g,min(g+20,240))))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
