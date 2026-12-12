"""Check predictions, then trace intervals independently of the word masks."""
from forecast import *
from math import comb
from mapdev import best,report


def score(data):
    comp=['ordered','context','near','reverse']
    summary={}
    for label in ['first','second','BH']:
        rr=[r for r in data if r['group']==label]
        row=dict(n=len(rr),families=len({r['family'] for r in rr}),
                 totals={k:sum(r['actual']==r[k] for r in rr) for k in comp})
        for c in comp[1:]:
            scores=Counter()
            for r in rr:
                scores[r['family']]+=int(r['ordered']==r['actual'])-int(r[c]==r['actual'])
            w,l=sum(x>0 for x in scores.values()),sum(x<0 for x in scores.values())
            p=sum(comb(w+l,i) for i in range(w,w+l+1))/(2**(w+l))
            row[c]=dict(win=w,loss=l,tie=len(scores)-w-l,p=p,adjusted=min(1.,9*p))
        row['alone']=[r['id'] for r in rr if r['ordered']==r['actual'] and all(r[c]!=r['actual'] for c in comp[1:])]
        summary[label]=row
    return summary


def check(folder,q):
    data=json.loads((HERE/'forecasts.json').read_text())
    tasks=defaultdict(list)
    for j,r in enumerate(data,1):
        r['id']=j
        tasks[r['group'],r['unit']].append(r)
    locator=Finder(q)
    position={r:j for j,r in enumerate(q)}
    traces=[]
    edges=[]
    prev=None
    counts=Counter()
    for g,k,fam,w,p,offset in blocks(folder):
        counts[g]+=1
        for r in tasks.pop((g,k),[]):
            a=r['start']-1
            r['actual']=' '.join(w[a:a+2])
            assert r['word']==a+1+offset
        keep=best(w,locator)
        if g!='BH' or len(keep)>=3:
            row=report(k,p,w,keep)
            row.update(group=g,family=fam,offset=offset)
            traces.append(row)
        pin=k.split('.')[0] if g=='BH' else 'QA'
        if prev and prev[0]==pin:
            origin=prev[2]
            dest=keep[0][2:4] if len(keep)>=3 else None
            distance=position[dest]-position[origin] if dest else None
            edges.append(dict(group=g,prior=prev[1],unit=k,before=addr(origin),after=addr(dest) if dest else None,
                              distance=distance,success=distance is not None and 0<distance<=40,
                              back=distance is not None and -40<distance<=0,
                              far=distance is not None and 40<distance<=80))
        prev=(pin,k,keep[-1][2:4]) if len(keep)>=3 else None
    assert not tasks
    return dict(summary=score(data),scores=[dict(id=r['id'],actual=r['actual']) for r in data]),dict(blocks=counts,traces=traces,edges=edges)


if __name__=='__main__':
    folder,q,write=cli()
    a,b=check(folder,q)
    print(a['summary'])
    save('scores.json',a,write)
    save('traces.json',b,write)
    for label in ['train','first','second','BH']:
        e=[r for r in b['edges'] if r['group']==label]
        print(label,len(e),sum(r['distance']!=None for r in e),[sum(r[k] for r in e) for k in ['success','back','far']])
