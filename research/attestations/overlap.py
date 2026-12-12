"""Measure the boundary of the second commentary and test control readings."""
from quotations import *
sys.path.insert(0,str(HERE.parent/'parallel-tablets'))
from addresses import chain,extend

D=24


def section(pars):
    s=''
    starts=[]
    for p in pars:
        starts.append(len(s))
        s+=clean(p)
    return s,starts


def compare(a,b,offset):
    x,y=a[0],b[0]
    pos=defaultdict(list)
    for i in range(len(x)-D+1):pos[x[i:i+D]].append(i)
    hits=[(i,j)for j in range(len(y)-D+1)for i in pos.get(y[j:j+D],[])]
    spans=extend(x,y,hits)
    n,f=chain(spans)
    r,_=chain(spans,True)
    return dict(sizes=[len(x),len(y)],matched=n,reverse=r,
                spans=[[i+1,j+1,l,locate(a,i)+offset,locate(b,j),locate(b,j+l-1)] for i,j,l in f])


def assess_join(root):
    t=dict(load(root,['AB00014','AB00021','BB00020','BB00001','BH09144','AB00005','AB00024']))
    result={}
    b=section(t['AB00021'])
    for label,i,j in [('first',0,37),('last',37,67),('all',0,67)]:
        result[label]=compare(section(t['AB00014'][i:j]),b,i)
        v=result[label]
        print(label,v['sizes'],v['matched'],v['reverse'],len(v['spans']),v['spans'][:1],v['spans'][-1:])
    patterns=['ما ترضى نفس لنفس','ما لا ترضى نفس لنفس','ثم حدكم تعلمون','ثم حدكم تعملون',
              'طایفة یظهر فیها','طایفة تظهر فیها','این لوح مرقوم نگردد','و یرزقهم بک',
              'والشكر لك يا رب العالمين']
    result['phrases']={s:{k:[j for j,p in enumerate(ps,1) if clean(s)in clean(p)]for k,ps in t.items()
                        if any(clean(s)in clean(p)for p in ps)}for s in patterns}
    # Remove entire paragraphs containing the readings in both records.
    tail=t['AB00014'][37:]
    short=t['AB00021'][:]
    tail[14]=short[13]=short[14]=''
    result['without_readings']=compare(section(tail),section(short),37)
    return result


if __name__=='__main__':
    a=cli()
    output('overlap.json',assess_join(a.collection),a.write)
