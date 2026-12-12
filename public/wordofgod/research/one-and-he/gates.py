"""Count eleven references by inventory heading, and annual vocabulary near two subjects."""
from between import HERE,records,paragraphs,normalize,tokens,positions
import json,re,sys
from collections import Counter
from pathlib import Path
YEAR=re.compile('[وفبل]?(ال)?(عام|اعوام|سنة|سنه|سنين|سنوات|حول|احوال|سال|سالها|سالا|سالگي)')
LEVEL=re.compile('[وفب]?(ال)?(مراتب|مرتبة|مرتبه|درجة|درجه|درجات)')
BAL=re.compile('ميزان|ترازو')
ACC=re.compile('حساب|حسيب|تحسب|حاسب|محاسبه')
def hit(w,term):return [i for i,x in enumerate(w) if term.fullmatch(x)]
def analyze(f):
    x=json.loads((HERE.parent/'last-gate/key.json').read_text())['comparison']['rows']
    d={p:[u,g] for p,u,g,*r in x}
    b=[];a=[];tot=Counter()
    for k,m,raw in records(f):
        address=None
        for p,s in enumerate(paragraphs(raw),1):
            if k=='BB00003':
                if p in d:address=d[p]
                w=list(tokens(s))
                z=positions(w)
                for i in sorted(set(z.get('11',[]))):
                    marks=[key for key,term in [('year',YEAR),('stage',LEVEL)] if any(abs(i-j)<=4 for j in hit(w,term))]
                    if all(any(y in t for t in w) for y in ('موت','بعث')):marks.append('both')
                    if all(any(y in t for t in w) for y in ('نزل','عدد')):marks.append('reference')
                    b.append([p,address,i+1,marks])
            else:
                w=normalize(s).split()
            left=[i for i,t in enumerate(w) if BAL.search(t)]
            if not left:continue
            right=[i for i,t in enumerate(w) if ACC.search(t)]
            y=hit(w,YEAR)
            for i in left:
                for j in right:
                    if not 0<abs(i-j)<=45:continue
                    key=k[:2]+(' forward' if i<j else ' reverse')
                    tot[key]+=1
                    if any(min(i,j)-20<=h<=max(i,j)+20 for h in y):
                        a.append([k,p,i+1,j+1])
    return dict(counts=tot,near=sorted(a),refs=b,labels=len(d),eleventh=[p for p,v in d.items() if v[1]==11])
if __name__=='__main__':
    z=analyze(Path(sys.argv[1]))
    path=HERE/'gates.json'
    data=json.dumps(z,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n'
    if '--create' in sys.argv:
        with path.open('x') as out:out.write(data)
    else:assert path.read_text()==data
    print(z['counts'],len(z['near']),z['near'][:20],len(z['refs']),z['eleventh'])
    print([r for r in z['refs'] if r[-1]][:32])
