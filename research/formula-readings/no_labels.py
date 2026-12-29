"""Locate contiguous stretches by two lists of sizes alone.
python3 -B no_labels.py RAW OUT
Uses no corrected heading index, matches, text similarity, or run lengths.
"""
import csv,sys
from pathlib import Path
import numpy as np
from spirit import inventory,write


def runs(score):
    # End coordinates are zero based and inclusive. Earliest end wins a tie.
    buf=np.zeros((score.shape[0]+1,score.shape[1]+1),np.int32)
    for k,row in enumerate(score,1):
        buf[k,1:]=np.maximum(0,buf[k-1,:-1]+row)
    i,j=map(int,np.unravel_index(np.argmax(buf),buf.shape))
    total=int(buf[i,j])
    k=0
    while buf[i-k,j-k]>0:k+=1
    return i-k,j-k,k,total


def shuffle(n,block,seed,draws):
    rg=np.random.default_rng(seed)
    order=np.tile(np.arange(n,dtype=np.int32),(draws,1))
    for i in range(0,n,block):
        size=min(n-i,block)//2
        a=rg.permuted(order[:,:size]*0+np.arange(size),axis=1)
        order[:,i:i+size*2:2]=i+2*a
        order[:,i+1:i+size*2:2]=i+2*a+1
    assert np.all(np.sort(order,axis=1)==np.arange(n))
    return order


def top(score,orders):
    n=len(orders)
    m=score.shape[1]
    res=[]
    for group in np.array_split(orders,(n+127)//128):
        old=np.zeros((len(group),m+1),np.int32);new=old.copy()
        hi=np.zeros(len(group),np.int32)
        for row in group.T:
            np.maximum(0,old[:,:-1]+score[row],out=new[:,1:])
            np.maximum(hi,new.max(axis=1),out=hi)
            old,new=new,old
        res.extend(hi)
    return np.asarray(res)


def solve(x,y,da=71420,draws=999):
    err=abs(np.asarray(x)[:,None]-np.asarray(y)[None,:])
    s=np.where(err<=50,2,np.where(err<=100,0,-3)).astype(np.int32)
    bg=[]
    for i,b in enumerate([len(x),20]):
        order=shuffle(len(x),b,da+i,draws)
        values=top(s,order)
        for l,k in zip(order[:3],values):
            assert runs(s[l])[-1]==k
        bg.append(values)
    path=[]
    while True:
        i,j,k,total=runs(s)
        a,b=[(1+int((v>=total).sum()))/(draws+1)for v in bg]
        keep=int(k>0 and max(a,b)<=.01)
        path.append(dict(step=1+len(path),i=i+1,j=j+1,length=k,score=total,
                         global_p=a,local_p=b,keep=keep))
        if not keep:break
        s[i:i+k,:]=-100000
        s[:,j:j+k]=-100000
    return path,bg


def read_raw(out):
    lines=csv.DictReader((out/'red-lines.csv').open())
    places=[(int(r['ms']),int(r['row']))for r in lines if int(r['short'])]
    y=[(c-a)*17+d-b-1 for (a,b),(c,d)in zip(places,places[1:])]
    return places,y


def run(raw,out):
    sizes=[len(s)for _,_,s in inventory(raw)]
    places,n=read_raw(out)
    path,bg=solve(sizes,[50*k for k in n])
    for r in path:
        a,b=places[r['j']-1]
        r.update(scan=a,line=b)
        print(r)
    write(out/'red-unaided.csv',path)
    write(out/'red-unaided-null.csv',[dict(draw=t+1,anywhere=a,local=b)
                    for t,(a,b)in enumerate(zip(*bg))])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
