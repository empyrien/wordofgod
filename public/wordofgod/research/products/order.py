"""Two-text check of a complete shared order, the masked intervals and word forecasts."""
from pathlib import Path
import sys, json,argparse
sys.dont_write_bytecode=True
from chain import *
from products import HERE

def union(spans):
    n=z=0
    for a,b in sorted(spans):
        n+=max(0,b-max(a,z));z=max(z,b)
    return n

def order(d,h,pivots):
    starts=[[a['start'][j][0]for a in pivots]for j in (1,2)]
    r=[(s[0][0],s[-1][2])for s in h]
    rows=[]
    for i,(st,end)in enumerate(r):
        gaps=[[max(0,b[j]-end[j],st[j]-z[j])for k,(b,z)in enumerate(r)if k!=i]for j in range(2)]
        rows.append(dict(start=[where(t,a)for t,a in zip(d,st)],end=end,
            closest=[min(g)if g else None for g in gaps],
            common=union([(a[0],b[0])for a,_,b in h[i]]),
            intervals=[bisect_right(sorted(s),a)for s,a in zip(starts,st)]))
    inside=[i for i,row in enumerate(rows)if 0<row['intervals'][0]<len(pivots)]
    within=[i for i,(s,e)in enumerate(r)if min(starts[0])<=s[0]<=max(starts[0])]
    def stats(sel):
        rev=[[i,j]for i,j in combinations(sel,2)if r[i][0][1]>r[j][0][1]]
        return dict(blocks=len(sel),paragraphs=len({rows[i]['start'][0][2]for i in sel}),
                    right=sum(rows[i]['intervals'][0]==rows[i]['intervals'][1]for i in sel),reversals=rev)
    return dict(rows=rows,overall=stats(range(len(rows))),internal=stats(within),
                within_brackets=stats(inside),covered=[union([(a[j],b[j])for s in h for a,_,b in s])for j in (0,1)],
                lengths=[len(t['s'])for t in d],unique=sum(1+b[0]-a[0]for s in h for a,b,z in s))

def filtered(d,blocks,pivots,root):
    candidates=[]
    for r in blocks:
        for a,b,e in r:
            for n in range(b[0]-a[0]+1):
                loc=tuple(v+n for v in a)
                if any(any(loc[j]<row['end'][j+1]+80 and loc[j]+36>row['start'][j+1][0]-80 for j in (0,1))for row in pivots):continue
                candidates.append(loc)
    words={d[0]['z'][i:i+36]for i,j in candidates}
    for k,t in load(root):
        if k[:2]!='BB' and k not in DOC[:2]:continue
        p=loose(norm(' '.join(t)))
        words.difference_update(p[i:i+36]for i in range(len(p)-35))
    runs=[]
    for loc in candidates:
        if d[0]['z'][loc[0]:loc[0]+36]not in words:continue
        if runs and all(p==q+1 for p,q in zip(loc,runs[-1][1])):runs[-1][1]=loc
        else:runs.append([loc,loc])
    out=[]
    for a,b in runs:
        if not out or not all(0<x-y<=116 for x,y in zip(a,out[-1][-1][1])):out.append([])
        out[-1].append((a,b,[j+36 for j in b]))
    return out

def forecast(d,root):
    src,tgt=d
    queries=[line.split('|')[2].strip()for line in (HERE/'between.md').read_text().splitlines()if re.match(r'^\| [0-9]',line)]
    queries.append('يقلب كيف يشاء انه لهو المهيمن المتعال')
    w=tgt['pos']
    win=[(86900,w[23570])]*2+[(w[23570]+1,w[23626])]*2+[(79683,80342)]+[(80342,86400)]*3+[(88398,89218)]*2+[(89218,90180),(w[23570]+1,w[23626])]
    assert len(win)==len(queries)==12
    result=[]
    for probe,(x,y)in zip(queries,win):
        s=norm(probe);positions=count(tgt['s'],s)
        grams=set(s[j:j+12]for j in range(len(s)-11))
        candidates=[(j,tgt['s'][j:j+12]) for j in range(len(tgt['s'])-11)if tgt['s'][j:j+12]in grams]
        size,a,b=best_gram(candidates,len(s))
        result.append(dict(phrase=probe,window=[x,y],strict=[where(tgt,j)for j in positions],
            loose=[where(tgt,j)for j in count(tgt['z'],loose(s))],
            donor=[where(src,j)for j in count(src['s'],s)],
            matched=[j for j in positions if x<j<y],closest=[size,len(grams),where(tgt,a)if size else None,b]))
    rings={}
    for k,t in load(root):
        if k[:2]not in ('BH','BB'):continue
        s=norm(' '.join(t))
        probes=['خاتم في يدي','خاتمة في يدي','خاتم في يد من','يقلب كيف يشاء','و اعداد واحد الاول','خاتما في يدي']
        if 'خاتم'not in s:continue
        rec={a:[i for i,p in enumerate(t,1)if norm(a)in norm(p)]for a in probes if norm(a)in s}
        if any('خاتم'in a for a in rec):rings[k]=rec
    return dict(answers=result,rings=rings)

def main(root):
    d=[index(dict(load(root,[k]))[k])for k in DOC[2:]]
    pivots=json.loads((HERE/'chain.json').read_text())['triples'][7]['blocks']
    out=forecast(d,root)
    for k in (24,36,48):
        h=blocks(d,k)
        out[str(k)]=order(d,h,pivots)
        if k==36:out['withheld']=order(d,filtered(d,h,pivots,root),pivots)
    return out

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    data=main(args.folder)
    save('order.json',data,args.write)
    for k in ['24','36','48','withheld']:
        t=data[k];print(k,t['unique'],t['covered'],[(t[m]['blocks'],len(t[m]['reversals']),t[m]['right'])for m in ('overall','internal')])
    for r in data['answers']:print(r['phrase'][:14],r['matched'],r['closest'][:3])
