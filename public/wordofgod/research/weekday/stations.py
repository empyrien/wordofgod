"""The two bridge prompts, alternative wordings, and two predeclared sets of outputs."""
import argparse,sys,re
from collections import Counter
from pathlib import Path
from bisect import bisect_right
sys.dont_write_bytecode=True
from matching import normalize,load,save
PROMPTS={'BB00002':70427,'BH01401':297}
SAYING='انا هو و هو انا الا انه هو هو و انا انا'.split()
LABELS=['انا هو','هو انا','هو هو','انا انا']
INTRO=['اني انا الله','انه هو الله','انه','اني']
ENDINGS=['هو','انا','هو','انا']
def terms(flip):
    return [s+' لا اله الا '+({'هو':'انا','انا':'هو'}[e] if flip else e)for s,e in zip(INTRO,ENDINGS)]

def locate(t,starts,pattern):
    out=[]
    for m in re.finditer('(?='+pattern.replace(' ','')+')',t):
        out.append([bisect_right(starts,m.start())-1,m.start()])
    return out

def window(hits):
    positions={}
    best=[]
    for idx,label in sorted((x[0],j)for j,h in enumerate(hits)for x in h):
        positions[label]=idx
        subset=sorted([j for j,p in positions.items()if idx-p<200])
        if len(subset)>len(best):best=subset
    return best

def main(folder):
    cases={}
    groups=Counter()
    contexts={}
    for k,ps in load(folder):
        if k[:2]not in ['BH','BB']:continue
        norm=[normalize(x)for x in ps]
        t=''.join(norm).replace(' ','')
        if not any(s in t for s in ('اناهووهوانا','هواناواناهو','انهلاالهالا','انيلاالهالا',
                                     'انيانااللهلاالهالا','انههواللهلاالهالا','مقامانا','مقامهو','مقامانههو','مقامانيانا')):continue
        words=' '.join(norm).split()
        starts=[];n=0
        for x in words:starts.append(n);n+=len(x)
        def places(s):
            loc=locate(t,starts,s)
            return [i for i,j in loc]
        if k in PROMPTS:
            i=PROMPTS[k]
            answers=words[i:i+len(SAYING)]
            contexts[k]=(words[i-12:i],words[i+12:i+24])
            bridge=[(j,answers[j],answers[j]==SAYING[j])for j in [2,5,6,9,10,11]]
        else:bridge=[]
        formula=[places(s)for s in ['انا هو و هو انا','هو انا و انا هو',' '.join(SAYING)]]
        labels=[places('مقام '+prefix+s)for s,prefix in zip(LABELS,['','','(?:انه)?','(?:اني)?'])]
        if any(labels) or any(formula) or bridge:cases[k]=dict(formula=formula,labels=labels,bridge=bridge)
        for flip in [False,True]:
            role='alternative' if flip else 'forecast'
            hits=[locate(t,starts,s)for s in terms(flip)]
            peak=window(hits)
            if peak:
                groups[k[:2]+' '+role+' '+str(len(peak))]+=1
                if len(peak)>=2 or hits[0] or hits[1] or bridge:
                    cases.setdefault(k,{})[role]=dict(positions=[[x[0]for x in a]for a in hits],peak=peak)
    a,b=contexts.values()
    return dict(terms=terms(False),alternative=terms(True),cases=cases,
                prompt_flanks_equal=[x==y for x,y in zip(a,b)],distribution=groups)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    z=main(args.folder)
    save('stations.json',z,args.write)
    print(z['distribution'],z['prompt_flanks_equal'])
    for k,v in z['cases'].items():
        if any(v.get('formula',[])) or sum(map(bool,v.get('labels',[])))>=2:
            print(k,str(v)[:290])
