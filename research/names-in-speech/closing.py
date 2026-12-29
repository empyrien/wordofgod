"""Hold endings and their frequencies fixed. See closing-plan.md.
python3 -B closing.py RAW OUT EXECUTABLE [BH|AB [9999]]
"""
import sys,subprocess
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
from diagnose import data,write
from last import profile,read
from edge_null import numeric,check
from simulate import STYLES

METHODS={**STYLES,8:'pivot_terminal',9:'phrases_terminal',10:'fix_one',11:'fix_two',12:'ending_use'}


def rank(lex,parts):
    """By fraction at the edge, one pseudocount of each kind. Exact rational ties."""
    total=[Fraction(2) for _ in range(361)]
    ends=[Fraction(1) for _ in total]
    for q in parts:
        for j,f in enumerate(q.names):
            rows=lex.rows_of[f]
            for r in rows:
                total[r]+=Fraction(1,len(rows))
                if j==len(q.names)-1 and q.last:ends[r]+=Fraction(1,len(rows))
    order=[]
    report=[]
    for start in range(0,361,19):
        for k,r in enumerate(sorted(range(start,start+19),key=lambda r:ends[r]/total[r])):
            order.append(r)
            report.append(dict(row=r+1,group=start//19+1,packet=k//5+1,tokens=round(float(total[r]-2),5),
                               last=round(float(ends[r]-1),5),frequency=round(float(ends[r]/total[r]),7)))
    return order,report


def main(raw,out,exe,mode='BH',n=9999):
    raw,out,n=Path(raw),Path(out),int(n)
    out.mkdir(parents=True,exist_ok=True)
    lex,p,m=data(raw,mode)
    profile(raw,p,lex,m)
    idx=[q.no for q in p if q.order>=4]
    assert all(p[j].no==j for j in idx)
    order,frequencies=rank(lex,p)
    inp=numeric(lex,p,m)+' '.join(map(str,[*(int(q.last) for q in p),len(idx),*idx,*order]))+'\n'
    aim={s:check(p,lex,m,bool(s)) for s in (0,-1)}
    assert len(idx)==sum(aim[0][::4])
    print(mode,len(p),len(idx),flush=True)
    v=subprocess.run([str(Path(exe).resolve()),str(n),str(n),'closing'],input=inp,text=True,check=True,
                     stdout=subprocess.PIPE).stdout
    hist=defaultdict(Counter)
    move=defaultdict(Counter)
    diag=defaultdict(Counter)
    for line in v.splitlines():
        style,i,*vec=map(int,line.split(','))
        assert len(vec)==18+len(idx)
        if style<=0:assert all(a==b for j,(a,b) in enumerate(zip(aim[style],vec)) if j%4!=3)
        t,e=sum(vec[:16:4]),sum(vec[1:16:4])
        assert 0<=e<=t
        hist[style][t,e]+=1
        move[style]['rows']+=vec[16]
        move[style]['texts']+=vec[17]
        for j,x in zip(idx,vec[18:],strict=True):
            assert x in (0,1,2,3,6,7)
            if not x&1:assert x&2 and bool(x&4)==p[j].at_end
            diag[style,j][x]+=1
    rows=[]
    dist=[]
    hits=[]
    frozen={(r['method'],int(r['all_paths']),int(r['final_word'])):int(r['count'])
            for r in read(Path(__file__).parent/'data'/(mode+'-edge-hist.csv'))
            if r['group']=='both' and r['path']=='winner'}
    for s,d in sorted(hist.items()):
        name=METHODS[s]
        count=sum(d.values())
        assert count==(1 if s<=0 else n)
        if n==9999 and 2<=s<=7:
            assert {(k,x,y):z for (k,x,y),z in frozen.items() if k==name}=={(name,x,y):z for (x,y),z in d.items()}
        for j in idx:
            q=p[j]
            a=diag[s,j]
            assert sum(a.values())==count
            hits.append(dict(method=name,id=q.ref['work'],paragraph=q.original,draws=count,
                     changed=a[1]+a[3]+a[7],retained=count-a[0]-a[1],last=a[6]+a[7],last_if_changed=a[7]))
        for (t,e),z in sorted(d.items()):
            dist.append(dict(method=name,selected=t,last=e,count=z))
        ge=sum(z for (t,e),z in d.items() if t>=9)
        ok=sum(z for (t,e),z in d.items() if t>=9 and e==t)
        rows.append(dict(method=name,total=count,rows_moved=round(move[s]['rows']/count,2),
                  sequences_moved=round(move[s]['texts']/count,2),n_at_least_9=ge,n_all_last=ok,
                  rate=round(ok/count,7),conditional=round(ok/ge,7) if ge else '',
                  n_exactly_9=sum(z for (t,e),z in d.items() if t==9),nine_last=d[9,9],
                  n_selected=sum(t*z for (t,e),z in d.items()),n_last=sum(e*z for (t,e),z in d.items())))
        print(*list(rows[-1].values())[:8])
    for name,tab in [('closing',rows),('closing-hist',dist),('closing-fixed',hits),('ending-use',frequencies)]:
        write(out/(mode+'-'+name+'.csv'),' '.join(tab[0]),tab)


if __name__=='__main__':main(*sys.argv[1:])
