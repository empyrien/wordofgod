"""Check the tree quotation, fida clauses, names and fourth term in the five."""
from pathlib import Path
from collections import defaultdict, Counter
from bisect import bisect_right
import sys, re, argparse
sys.dont_write_bytecode=True
from ant import PAT, positions, minspans, ORDER, load, normalize, save

KEYS=('القوة و الجبروت فداه','العز و الياقوت','القوة و الياقوت','الظهور و الناسوت',
      'العزة و الياقوت','الملك و الملكوت فداه','القدرة و اللاهوت فداه','الظهور و الناسوت فداه')
RIVALS=ORDER[:5]+['الباهوت','الهاهوت','الياهوت']
FIDA=['فداه','الفداء']
NAMES=['محمد','احمد']
WILD=re.compile('(?:[وفب]?(?:'+'|'.join(RIVALS+FIDA+NAMES)+'))$')
def terms(t):
    return [(i,w if w in RIVALS+FIDA+NAMES else w[1:])for i,w in enumerate(t,1)if WILD.fullmatch(w)]

def passages(t,heads):
    items=terms(t)
    freq=Counter(w for i,w in items if w in RIVALS)
    echoes=[]
    names=[]
    for j,(i,x) in enumerate(items):
        if x not in RIVALS:continue
        for n,w in items[j+1:]:
            if n>i+8:break
            if w in FIDA:echoes.append([bisect_right(heads,i),i,x,n,w])
        if x in RIVALS[:5]:
            for n,w in items:
                if n>i+8:break
                if n>=i-8 and w in NAMES:names.append([bisect_right(heads,i),i,x,n,w])
    return freq,echoes,names

def overlap(raw,q,grams):
    matches=[(i,raw[i:i+12])for i in range(len(raw)-11)if raw[i:i+12]in grams]
    total=len({s for j,s in matches})
    if total*4<len(grams) and q[:20]not in raw and q[-20:]not in raw:return
    # Score work-wide distinct hits as planned, also report the strongest local passage.
    best=(0,0,0);b=0;sub=Counter()
    for i,(j,m)in enumerate(matches):
        sub[m]+=1
        while j+12-matches[b][0]>2*len(q):
            a=matches[b][1];sub[a]-=1
            if not sub[a]:del sub[a]
            b+=1
        if len(sub)>best[0]:best=(len(sub),matches[b][0],j+12)
    return dict(score=total,first=matches[0][0],end=matches[-1][0]+12,local=best,
                opening=q[:20]in raw,closing=q[-20:]in raw)

def intervals(t):
    s=' '.join(t)
    items=positions(s,PAT.finditer(s))
    four=minspans(items,[1,3,4,5])
    five=minspans(items,[1,2,3,4,5])
    strict=[a for a in four if not any(a[0]<j<a[-1]and w==2 for j,w in items)]
    return dict(four=len(four),five=len(five),strict=strict,
                exact=[a for a in strict if ''.join(t[max(0,a[2]-3):a[2]]) .endswith('العزوالياقوت')])

def check(t,a,b):
    return [intervals(t[max(0,a-500):a]),intervals(t[b:b+500])]

def main(root):
    k0='BH00004'
    p=dict(load(root,[k0]))[k0][720]
    q=normalize(p).split('قوله الحق ')[-1].removesuffix(' انتهي').replace(' ','')
    assert q.startswith('واجعلاللهم')and q.endswith('ولايرجعالي')
    grams={q[j:j+12]for j in range(len(q)-11)}
    quotes={};tally=defaultdict(Counter)
    hit={s:[] for s in KEYS}
    calls={};people={};controls={}
    for k,ps in load(root):
        if k[:2]not in ('BH','BB'):continue
        t=[];heads=[]
        for p in ps:
            heads.append(len(t)+1)
            t.extend(normalize(p).split())
        s=' '.join(t);raw=''.join(t)
        v=overlap(raw,q,grams)
        if v:
            idx=[];n=0
            for w in t:idx.append(n);n+=len(w)
            for label,(x,y)in [('whole',(v['first'],v['end'])),('local',v['local'][1:])]:
                a=bisect_right(idx,x)-1;b=bisect_right(idx,y-1)
                v[label+'_range']=[a+1,b,bisect_right(heads,a+1),bisect_right(heads,b)]
                v[label+'_sides']=check(t,a,b)
            quotes[k]=v
        if 'الياقوت'in raw:
            u=intervals(t)
            if u['four']:controls[k]=u
        for key in KEYS:
            word=key.replace(' ','')
            if word not in raw:continue
            hit[key].append([k,len(re.findall('(?<!\\S)'+key+'(?= |$)',s)),raw.count(word),
                             [i for i,p in enumerate(ps,1)if word in normalize(p).replace(' ','')]])
        counts,fida,names=passages(t,heads)
        tally[k[:2]].update(counts)
        if fida:calls[k]=fida
        if names:people[k]=names
    best=sorted([k for k in quotes if k.startswith('BB')],key=lambda k:(-quotes[k]['score'],k))
    return dict(tally=tally,shingles=len(grams),letters=len(q),quotes=quotes,leader=best[:1],
                control=controls,probe=hit,fida=calls,names=people)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    data=main(args.folder)
    save('tree.json',data,args.write)
    print(data['shingles'],data['tally'])
    print([(k,v['score'],v['local_range'])for k,v in data['quotes'].items()])
    print(list(data['fida']),list(data['names'])[:25])
