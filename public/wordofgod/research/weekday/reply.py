"""Test the other three-preposition opening, speaker exchange and reversed parallel runs."""
import re,sys,argparse
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode=True
from matching import normalize,load,save

# Anchor phrases at written words. Require at least two letters before the suffix.
PHRASE=re.compile('([بلك])?(.{2,})([هي])$')
FREE={'في','من','الي','علي','عن','مع','قبل','بعد','عند','دون','فوق','تحت','بين'}
TARGET='بان هذا لجمال الذي اليه توجهت كل الممكنات'.split()

def clause(w,i):
    if i>=len(w):return
    if w[i]in FREE:
        if i+1>=len(w):return
        m=PHRASE.fullmatch(w[i+1])
        if m:return (w[i],w[i+1][:-1],m[3],i+2)
    else:
        m=PHRASE.fullmatch(w[i])
        if m and m[1]:return (m[1],m[2],m[3],i+1)

def series(w):
    for i,x in enumerate(w):
        if x not in FREE and x[:1]not in 'بلك':continue
        a=clause(w,i)
        if not a:continue
        b=clause(w,a[-1])
        if not b or a[1:3]!=b[1:3] or a[0]==b[0]:continue
        c=clause(w,b[-1])
        if not c or a[1:3]!=c[1:3]or c[0]in [a[0],b[0]]:continue
        yield i,a[1],a[2],(a[0],b[0],c[0])

def main(folder):
    heads={};stack={};counts=Counter()
    for k,ps in load(folder):
        if k[:2]not in ['BB','BH']:continue
        x=normalize(' '.join(ps))
        w=x.split()
        seq=list(series(w))
        if seq:counts[k[:2]+' records']+=1
        counts[k[:2]+' runs']+=len(seq)
        for n,(i,t,s,a)in enumerate(seq):
            for j,u,r,b in seq[n+1:]:
                if j-i>120:break
                if u!=t or s==r:continue
                tag='reverse' if a==b[::-1]else 'same'if a==b else 'other'
                counts[k[:2]+' '+tag]+=1
                stack.setdefault(k,[]).append([i,j,t,s,r,a,b,tag])
        if 'فوق' in x:
            a=[i for i in range(len(w)-1)if w[i]in ['فوق','وفوق','ففوق']and w[i+1]=='راسي']
            b=[i for i in range(len(w)-1)if w[i]in ['فوق','وفوق','ففوق']and w[i+1]=='راسه']
            pairs=[[i,j,w[i-1]if i else '',w[j-1]if j else '']for i in a for j in b if abs(i-j)<=160]
            if a or b:heads[k]=[a,b,pairs]
        if k=='BH04754':
            assert w[51:55]=='في نفسه بنفسه لنفسه'.split()
            report=dict(preceding=w[48:51],next_words=w[55:63],positions=[i+1 for i,s in enumerate(TARGET)if w[55+i]==s],
                        head_words=[s for s in w[55:215]if 'راس'in s])
    return dict(counts=counts,stack=stack,above=heads,control=report)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    z=main(args.folder)
    save('reply.json',z,args.write)
    print(z['counts'],z['stack'],{k:x for k,x in z['above'].items()if x[2]},z['control'])
