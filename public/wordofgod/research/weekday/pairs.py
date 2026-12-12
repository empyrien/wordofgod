"""Measure the two inventory texts, two petition forecasts and four-by-four rubric candidates."""
from pathlib import Path
from collections import Counter,deque
from difflib import SequenceMatcher
import sys,re,argparse
sys.dont_write_bytecode=True
from matching import normalize,clean,load,save

NAMES=dict(zip(['هو','الله','انا','انت'],'HGIT'))
JOINED={a+b:i+j for a,i in NAMES.items()for b,j in NAMES.items()}
MARKERS=['بالله الله','يا من له','بسم الله','سبحانك']
PRED='النوروت الكبروت العززوت العلموت القدروت الحببوت الشرفوت العليوت القدموت الازلوت القربوت الصبروت'.split()
PREFIX='HH GG II TT HG GH HI IH GI IG HT IT TG TH GT TI'.split()
WIDTH=1800
def parse(p):
    out=[]
    for phrase in re.split('يا من (?:له )?',normalize(p))[1:]:
        t=phrase.split()
        out.append(t[2]if t[1]=='و'else t[1].removeprefix('و'))
    return out

def coverage(a,b):
    blocks=SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks()
    keep=[list(m)for m in blocks if m.size>=30]
    covered=sum(n for i,j,n in keep)
    return dict(short=len(a),long=len(b),covered=covered,fraction=covered/len(a),runs=keep)

def compare(long,short):
    a0,a1=clean(' '.join(short[:10])),clean(short[12])
    b0,b1=clean(' '.join(long[:13])),clean(' '.join(long[14:]))
    ans=parse(short[11])
    s=parse(long[13])
    groups=[s[:12],s[12:],*[parse(p)for p in long[14:17]]]
    return dict(
        left=coverage(a0,b0),right=coverage(a1,b1),combined=coverage(a0+a1,b0+b1),
        predicted=PRED,positions=[i+1 for i,(x,y)in enumerate(zip(PRED,ans))if x==y],
        opening=normalize(short[11]).split()[:2]==['الله','هو'],
        short=[parse(p)for p in short[10:]],long=groups,
        long_sizes=list(map(len,groups)),short_sizes=[len(parse(p))for p in short[10:]])

def runs(words):
    rows=[]
    for i,w in enumerate(words):
        if w in JOINED:s=JOINED[w];j=i+1
        elif w in NAMES and i+1<len(words)and words[i+1]in NAMES:
            s=NAMES[w]+NAMES[words[i+1]];j=i+2
        else:continue
        x=' '.join(words[j:j+3])+' '
        tag=next((z+1 for z,m in enumerate(MARKERS)if x.startswith(m+' ')),0)
        rows.append((i,s,j,tag))
    return rows

def best(rows,markers=False):
    q=deque()
    live=Counter()
    sample=[]
    peak=0
    for i,s,j,t in rows:
        if markers and not t:continue
        q.append([i,s,t])
        live[s]+=1
        while j-q[0][0]>WIDTH:
            a=q.popleft()[1];live[a]-=1
            if live[a]==0:del live[a]
        if len(live)>peak:sample=list(q);peak=len(live)
    return peak,sample

def main(folder):
    keys=['BB00110','BB00245']
    ps=dict(load(folder,keys))
    result=compare(*[ps[k]for k in keys])
    tallies=Counter()
    bests={}
    controls=[result['long'][0],PRED,result['long'][1],result['short'][0],result['short'][1]]
    lists=[[]for _ in controls]
    openers={m:[]for m in ['هو هو بالله الله','انا انا بالله الله','انت انت بالله الله','الله الله بالله الله','هو الله يا من له','الله هو يا من له','انا الله بسم الله']}
    for k,paras in load(folder):
        if k[:2]not in ('BH','BB'):continue
        text=normalize(' '.join(paras))
        letters=text.replace(' ','')
        for m in openers:
            if m.replace(' ','')in letters:openers[m].append(k)
        # An ordered subsequence of second nouns anywhere in the same record.
        # This is a deliberately generous screen, including joined conjunctions.
        for n,pattern in enumerate(controls):
            j=0
            for s in pattern:
                i=letters.find(s,j)
                if i<0:break
                j=i+len(s)
            else:lists[n].append(k)
        words=text.split()
        r=runs(words)
        for flag in [False,True]:
            m,q=best(r,flag)
            tallies[k[:2]+(' marked 'if flag else ' raw ')+str(m)]+=1
            if m>=(1 if flag else 6) or k in keys:
                bests.setdefault(k,dict(tokens=len(words)))['marked' if flag else 'raw']=[m,q]
    return dict(comparison=result,series=lists,openers=openers,counts=tallies,
                cases=bests,width=WIDTH,markers=MARKERS,forecast=PREFIX)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    z=main(args.folder)
    save('pairs.json',z,args.write)
    print(z['counts'],z['series'])
    print({k:len(v)for k,v in z['openers'].items()})
    r=z['comparison']
    for k in ('left','right','combined'):print(k,r[k]['covered'],r[k]['short'],r[k]['fraction'])
    print(r['positions'],r['long_sizes'],r['short_sizes'],r['long'][0],r['short'][1])
