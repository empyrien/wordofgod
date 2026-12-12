"""Check exact declarations in the original texts, including negative comparisons."""
from pathlib import Path
from collections import Counter
from bisect import bisect_right
import re,sys,argparse
sys.dont_write_bytecode=True
from matching import normalize,load,save

PERSON={'هو':'H','انا':'I','انت':'T'}
ANCHOR=re.compile('لاالهالا(هو|انا|انت)')
LEAD='[وف]?[بلك]?'
FULL={'I':'انن?ي','H':'انه','T':'انك'}
BEGIN={k:re.compile(LEAD+'(?:'+FULL[v]+'(?:'+k+'(?:الله)?)?|'+k+'الله)$') for k,v in PERSON.items()}
OPEN='انني انا اول من اقبل اليه'.replace(' ','')
VERBS=['اقبل','نطق','سمع']
WHOLE='انا هو و هو انا الا انه هو هو و انا انا'.replace(' ','')
GOAL='HH II HI IH'.split()

def find(t,starts,ends):
    out=[]
    for m in ANCHOR.finditer(t):
        if m.end()not in ends:continue
        i=bisect_right(starts,m.start())-1
        for j in range(max(i-4,0),i+1):
            s=t[starts[j]:m.start()]
            k=next((k for k,rx in BEGIN.items()if rx.fullmatch(s)),None)
            if k is not None:
                out.append([j,PERSON[k]+PERSON[m[1]],s]);break
    return out

def profession(t,starts):
    exact=[bisect_right(starts,m.start())-1 for m in re.finditer(OPEN,t)]
    chains=[]
    for m in re.finditer('اقبل',t):
        i=bisect_right(starts,m.start())-1
        q=t[m.end():(starts[i+18]if i+18<len(starts)else len(t))]
        if re.search('نطق.*سمع',q):chains.append(i)
    suffix=[]
    for m in re.finditer(WHOLE,t):
        i=bisect_right(starts,m.end()-1)-1
        q=t[m.end():starts[i+61]if i+61<len(starts)else len(t)]
        suffix.append([i,bool(re.search('اولمناقبلالي[هك]',q))])
    return exact,chains,suffix

def main(folder):
    result={}
    totals=Counter()
    chains={}
    for k,ps in load(folder):
        if k[:2]not in ('BB','BH'):continue
        x=normalize(' '.join(ps))
        t=x.replace(' ','')
        if 'اقبل' not in t and 'لاالهالا' not in t and WHOLE not in t:continue
        starts=[];n=0
        for s in x.split():starts.append(n);n+=len(s)
        exact,verbs,say=profession(t,starts)
        if any((exact,verbs,say)):chains[k]=[exact,verbs,say]
        all_rows=find(t,starts,set(starts+[n]))
        if not all_rows:continue
        result[k]=dict(rows=all_rows)
        for mode in ['all','two']:
            rows=[r for r in all_rows if mode=='all' or 'T'not in r[1]]
            totals[k[:2]+' '+mode+' declarations']+=len(rows)
            windows=[];mixed=[]
            for i,r in enumerate(rows):
                if i and r[0]-rows[i-1][0]<=60 and {r[1],rows[i-1][1]}=={'HI','IH'}:
                    mixed.append([rows[i-1][0],r[0]])
                if i<3 or r[0]-rows[i-3][0]>=200:continue
                g=[a[1]for a in rows[i-3:i+1]]
                windows.append([rows[i-3][0],r[0],g])
                totals[k[:2]+' '+mode+' windows']+=1
                if set(g)==set(GOAL):totals[k[:2]+' '+mode+' four']+=1
                if g==GOAL:totals[k[:2]+' '+mode+' order']+=1
            if mixed:result[k][mode+'_mixed']=mixed
            if windows:result[k][mode+'_windows']=windows
    return dict(cases=result,counts=totals,profession=chains)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    z=main(args.folder)
    save('useroles.json',z,args.write)
    print(z['counts'],len(z['cases']),len(z['profession']))
    for k,v in z['cases'].items():
        if v.get('two_mixed') or any(set(g)==set(GOAL)for _,_,g in v.get('two_windows',[])):
            print(k,len(v['rows']),v.get('two_mixed'),v.get('two_windows',[])[:4])
    print({k:v for k,v in z['profession'].items()if v[0]or v[2]})
