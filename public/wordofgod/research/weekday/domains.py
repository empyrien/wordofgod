"""Check the domain sequence, local stages, weekday strings and weekly letter assignments."""
import argparse, re, sys
from pathlib import Path
from collections import Counter
from itertools import permutations
sys.dont_write_bytecode=True
from matching import normalize, load, DOMAINS, STAGES, save, N

REALMS=DOMAINS[:2]+['لاهوت']+DOMAINS[3:]
def pattern(x):
    return re.compile(r'[وف]?[لبك]?(?:ال|ل)?(?:'+x+r')(?:ه|ها|هم|نا|ي|ك|كم)?$')
D=[pattern(x)for x in REALMS]
S=[pattern(x)for x in STAGES]
DAY=[re.compile('[وفبلك]?(?:يوم)?'+x+'$')for x in ['السبت','الاحد','الاثنين','الثلا?ثاء?','الاربعاء?','الخمي?ل?س','الجمع[ةه]']]
MARK=re.compile('ملكوت|جبروت|لاهوت|عظموت|قدروت|قهروت|هاهوت')
# Actual readings of the seven weekdays. Saturday first.
SERMON='كتاب مشية ارادة قدر قضاء امضاء اجل'.split()
WEEK=['مشية ارادة قدر قضاء اذن اجل كتاب'.split(),
      'فاطمة مشية ارادة قدر قضاء اذن اجل'.split(),['كتاب']+[None]*6]
def week_scores():
    def shifts(row):
        return [sum(row[i]==SERMON[(i+j)%7] for i in N) for j in N]
    return {k:dict(read=x,rotations=shifts(x))for k,x in zip(['BB00003','BB00014','BB00008'],WEEK)}

def scan(t):
    ds=[(i,next(j for j in N if D[j].fullmatch(w)))for i,w in enumerate(t)
        if MARK.search(w) and any(m.fullmatch(w)for m in D)]
    if not ds:return
    first={}
    edges=[set(),set()]
    for i,j in ds:
        first.setdefault(j,i)
        for z,u in enumerate([t[max(i-3,0):i],t[i+1:i+4]]):
            for w in u:
                for k,m in enumerate(S):
                    if m.fullmatch(w):edges[z].add((j,k))
    ts=list(first.values())
    return dict(order=list(first),first=ts,span=ts[-1]-ts[0]+1,
                seven=list(first)==list(N) and ts[-1]-ts[0]<140,
                adjacent=list(first)==list(N) and ts[-1]-ts[0]==6,
                before=sorted(edges[0]),after=sorted(edges[1]))

def main(folder):
    counts=Counter()
    days={}
    detail={}
    totals=Counter()
    maxima={}
    spans=Counter()
    for k,ps in load(folder):
        if k[:2]not in ('BB','BH'):continue
        group=k[:2]
        counts[group]+=1
        seq=[]
        for j,p in enumerate(ps,1):
            text=normalize(p)
            if any(x in text for x in ('السبت','الاثنين','الثلث','الثلاث','الاربع','الخمي','الجمع')):
                val=[d for w in text.split()for d,u in enumerate(DAY)if u.fullmatch(w)]
                seq.extend([[j,d]for d in val])
            if not MARK.search(text):continue
            r=scan(text.split())
            if not r:continue
            n=len(r['order'])
            totals[group+str(n)]+=1
            if n>=3 or r['before'] or r['after'] or k=='BH11092' or (k,j) in [('BB00038',66),('BB00055',7),('BB00110',14)]:
                detail[k+'.'+str(j)]=r
            if n==7:spans[group+str((r['seven'],r['adjacent']))]+=1
        if len(set(d for _,d in seq))>=3:days[k]=seq
    for side in ['before','after']:
        edges={k:x[side]for k,x in detail.items()if x[side]}
        stats=Counter()
        for p in permutations(N):
            hits=Counter()
            best=0
            for key,v in edges.items():
                n=sum(p[j]==k for j,k in v)
                best=max(n,best)
                if n>=5:hits[key.split('.')[0]]+=1
            stats[str((len(hits),best))]+=1
            if list(p)==list(N):maxima[side]=[len(hits),best]
        maxima[side+'_distribution']=stats
    return dict(counts=counts,domains=REALMS,stages=STAGES,domains_or_edges=detail,
                all_paragraphs=totals,sevens=spans,assignments=maxima,day_hits=days,week=week_scores())

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    z=main(args.folder)
    save('domains.json',z,args.write)
    print(z['all_paragraphs'],z['sevens'],z['assignments'],z['week'])
    print(list(z['day_hits']))
