"""Calibration and comparison for the trigram reader.
python3 -B sequence.py RAW PRIVATE
"""
import csv,sys,time,math
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import numpy as np
from maps import read,save
from rebuild import FAMILIES,LANG,SHIFTS,index
from calibration import tests,paragraphs,train_reader,SCALE
from claude_sequence import make_reader
import selection,supply

def build(w,b,meta,f,lang):
    paras=[' '.join(f[i]for i in p) for p in paragraphs(w,b,meta,'train',lang)]
    return make_reader(paras,f)

def units(v):
    assert np.isfinite(v).all() and np.all(np.abs(v)<=144.000001)
    return np.rint(v*SCALE).astype('<i4')

def check_gaps():
    v=['','ا','ب','ج','د']
    ev=make_reader(['ا ب ج','ب ب ا د','ج د ا ب د','د ج ج'],v)
    x=np.array([[1,2,1,2]+[2]*12,[1,2,1,2]+[3]*12],dtype='u4')
    mask=np.zeros((2,15),bool)
    assert (ev(x,mask)==0).all()
    mask[:,0]=True
    old=ev(x,mask)
    assert old[0]==old[1]
    mask[:,2]=True
    assert np.allclose(ev(x,mask),old*2)
    mask[0,1]=True
    assert ev(x,mask).shape==(2,)

def calibrate(engines,w,b,meta,dest):
    results=[];allrows=[]
    for lang in LANG:
        samp=list(tests(list(paragraphs(w,b,meta,'test',lang)),lang))
        z=np.array(samp,dtype=np.uint32).reshape(-1,16)
        ok=np.ones((len(z),15),bool)
        scores={tag:units(ev(z,ok)).reshape(-1,3)for tag,ev in engines.items()}
        for tag,arr in [(lang,scores[lang]),('either',np.maximum(*scores.values()))]:
            a,h,j=arr.T
            good=min((a>h).sum(),(a>j).sum())>=800
            results.append(dict(language=lang,reader=tag,n=len(arr),beats_stride=int((a>h).sum()),
                      ties_stride=int((a==h).sum()),beats_shuffle=int((a>j).sum()),
                      ties_shuffle=int((a==j).sum()),valid=int(good)))
            for i,(p,q,r)in enumerate(arr,1):
                allrows.append(dict(language=lang,reader=tag,draw=i,original=p,stride=q,shuffle=r))
    save(dest/'calibration.csv',results);save(dest/'contrast.csv',allrows)
    print(*results,sep='\n',flush=True)
    if not all(r['valid']for r in results):raise ValueError('Failed language control')

def full(tmp,w,e,dest):
    for family in FAMILIES:
        start=time.monotonic()
        xx,a=index(tmp,family)
        with (dest/(family+'-scores.i32')).open('wb')as h:
            for i in range(0,len(a),32768):
                z=a[i:i+32768]
                tokens=w[z[:,3:19]+1].astype('u4')
                ok=((z[:,2,None]>>SHIFTS)&1).astype(bool)
                s=np.stack([units(e[g](tokens,ok)) for g in LANG],axis=1).astype('<i4')
                s.tofile(h)
                if not i%(16*32768):print(family,i+len(z),len(a),round(time.monotonic()-start,1),flush=True)

def main(raw,tmp):
    check_gaps()
    v,f,w,b,end,meta=read(raw,tmp)
    assert f[0]==''and len(f)==len(set(f))==171621
    engines={lang:build(w,b,meta,f,lang) for lang in LANG}
    dest=tmp/'sequence';dest.mkdir(exist_ok=True)
    calibrate(engines,w,b,meta,dest)
    full(tmp,w,engines,dest)
    selection.main(raw,tmp,'sequence')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
