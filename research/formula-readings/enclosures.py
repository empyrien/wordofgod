"""Seek entire writings in the divergent sections. See enclosures-plan.md.
python3 -B enclosures.py RAW PREP PAGE_SEEK OUT
"""
from postal import read,write,sys,Path,docs,letters,inventory,search,check
from collections import defaultdict
from itertools import groupby

candidates={
 'BH00028':[(20,23),(25,27),(29,30),(32,34),(36,37),(39,41),(43,45)],
 'BH00341':[(12,13),(15,17),(19,20),(22,23),(25,26),(28,29)],
 'BH00299':[(21,23),(24,24),(25,25),(26,26),(27,28),(29,30),(31,31)]
}


def spans(raw,out):
    runs=defaultdict(list)
    for r in read(out/'heading-ends.csv'):
        if int(r['gap'])and not int(r['header']):
            runs[r['pin'],r['gap']].append(int(r['part']))
    names=set(candidates)|{h for h,g in runs}
    par={h:{p:s for p,k,s in z}for h,z in inventory(raw)if h in names}
    ans={};details=[]
    def take(h,i,j,name,trim=True):
        s=''.join(par[h][k]for k in range(i,j+1))
        clip=int(s.endswith('انتهي')and trim)
        if clip:s=s[:-5]
        tag=h+'-'+name
        assert tag not in ans
        ans[tag]=s
        details.append(dict(label=tag,parent=h,first=i,last=j,omit_stop=clip,n=len(s)))
    for h,rows in candidates.items():
        for k,(i,j)in enumerate(rows,1):
            take(h,i,j,str(k))
            if i<j and (h!='BH00299'or i==21):take(h,i+1,j,str(k)+'body')
    take('BH00299',21,31,'group');take('BH00299',22,31,'groupbody')
    take('BH00028',32,33,'4first');take('BH00028',34,34,'4second')
    for (h,g),vec in runs.items():take(h,min(vec),max(vec),'span'+g,False)
    write(out/'enclosure-queries.csv',details)
    return ans


def run(raw,prep,prog,out):
    check(prog)
    allq=spans(raw,out)
    print('queries',len(allq),sum(map(len,allq.values())),flush=True)
    hits=search(prog,'PI',inventory(raw),allq)
    hits+=search(prog,'INBA',docs(prep),allq)
    # Postal's neighbour fields concern a different set of units.
    for z in hits:
        del z['isolated'],z['others']
        if z['pass80']and z['name']!=z['label'].split('-')[0]:
            print(z['name'],z['label'],z['ratio'],z['first'],z['last'],z['whole'])
    write(out/'enclosure-hits.csv',hits)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
