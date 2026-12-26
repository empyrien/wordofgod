"""Repeat route selection for each ranking. See last-plan.md and edge-null-plan.md.
python3 -B edge_null.py RAW OUT EXECUTABLE [BH|AB [99999 9999]]
"""
import sys,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from simulate import numeric,STYLES,exhaust
from diagnose import write,data,trace,route
from last import profile


def check(parts,lex,m,reverse):
    target=[0]*16
    pos=list(range(route.ROWS))[::-1 if reverse else 1]
    for q in parts:
        i=8*int(not q.speech)+4*q.half
        b,end=route.route(q.names,q.disc,m[q.half][2],pos,lex)
        if len(trace(end))>=4:
            target[i]+=1
            target[i+1]+=int(q.last and end[3]==len(q.at)-1)
        v,_,_=exhaust(q,lex,m,reverse)
        if v[2]>0:target[i+2]+=1
    return target


def main(raw,out,exe,mode='BH',n=99999,k=9999):
    raw=Path(raw)
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    lex,p,m=data(raw,mode)
    profile(raw,p,lex,m)
    inputs=numeric(lex,p,m)+' '.join(str(int(q.last)) for q in p)+'\n'
    aim={style:check(p,lex,m,bool(style)) for style in (0,-1)}
    print(mode,'actual and reverse by stratum',aim,flush=True)
    s=subprocess.run([str(Path(exe).resolve()),str(n),str(k),'ends'],input=inputs,text=True,check=True,
                     stdout=subprocess.PIPE).stdout
    hist=defaultdict(Counter)
    for line in s.splitlines():
        style,i,*vec=map(int,line.split(','))
        assert len(vec)==16
        if style<=0:
            assert all(a==b for j,(a,b) in enumerate(zip(aim[style],vec)) if j%4!=3)
        for key,keys in [('speech',[0,4]),('other',[8,12]),('both',[0,4,8,12])]:
            for rule,g in [('winner',0),('allowed',2)]:
                t=sum(vec[u+g] for u in keys)
                e=sum(vec[u+g+1] for u in keys)
                assert 0<=e<=t
                hist[style,key,rule][t,e]+=1
    limits=[]
    distribution=[]
    for (style,key,rule),cells in sorted(hist.items()):
        actual=hist[0,key,rule]
        assert len(actual)==1
        a,b=next(iter(actual))
        count=sum(cells.values())
        assert count==(1 if style<=0 else int(n if style==1 else k))
        for (t,e),z in sorted(cells.items()):
            distribution.append(dict(method=STYLES[style],group=key,path=rule,all_paths=t,final_word=e,count=z))
        if style<=0:continue
        for criterion in ['all','at_least_9','exactly_9']:
            eligible=equal=0
            sum_t=sum_e=0
            for (t,e),z in cells.items():
                if (t<9 and criterion=='at_least_9') or (t!=9 and criterion=='exactly_9'):continue
                eligible+=z
                if t>=9 and e==t:equal+=z
                sum_t+=t*z
                sum_e+=e*z
            r=dict(method=STYLES[style],group=key,path=rule,filter=criterion,observed=a,observed_last=b,
                   total=count,draws=eligible,all_last=equal,paths=sum_t,ending=sum_e,
                   rate=round(equal/eligible,8) if eligible else '')
            limits.append(r)
            if key=='both' and criterion=='all' and rule=='winner':print(*r.values())
    for label,tab in [('edge-null',limits),('edge-hist',distribution)]:
        write(out/(mode+'-'+label+'.csv'),' '.join(tab[0]),tab)


if __name__=='__main__':main(*sys.argv[1:])
