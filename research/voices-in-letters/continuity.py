"""Search a second source for a single join and two successive joins.
python3 -B continuity.py RAW DATA
DATA must already contain panel.py's joins.csv.
"""
from pathlib import Path
import sys
from collections import Counter,defaultdict
from panel import corpus,fold,brackets,read,write


def inventory(raw):
    for pin,fam,lang,places,paragraphs in corpus(raw,('BB','BH','AB')):
        seq=[]
        coords=[]
        for i,par in zip(places,paragraphs):
            seq.extend(fold(w) for w in par)
            coords.extend(f'{i}.{j+1}' for j in range(len(par)))
        yield pin,fam,seq,coords


def prepare(joins,raw):
    groups=defaultdict(list)
    for r in joins.values():groups[r['id']].append(r)
    specs={}
    index=defaultdict(list)
    same={}
    successors={}
    for h,f,s,at in inventory(raw):
        if h not in groups:continue
        where={a:i for i,a in enumerate(at)}
        b=brackets(s)
        for r in groups[h]:
            key=r['key']
            n=int(r['join'])
            voice=int(r['voice']=='quoted')
            left,right=[b[x][voice] for x in (n,n+1)]
            w=max(left,right,key=len)
            a,c=int(r['first']),int(r['second'])

            def register(tag,positions,cut,full=False):
                z=[s[i] for i in positions]
                sig=tuple(z[:8]) if full else tuple(z[cut-4:cut+4])
                assert len(sig)==8
                assert (key,tag) not in specs
                specs[key,tag]=(z,cut,full)
                index[sig].append((key,tag))
                if tag in ('S','I','P'):same[key,tag]=(h,at[positions[0]])

            for tag in ('R','C','I'):
                loc=[where[i] for i in r[tag].split()]
                assert len(loc)==a+c
                assert tag!='I' or loc==list(range(loc[0],loc[0]+len(loc)))
                register(tag,loc,a)
            register('S',range(left.stop-a,right.start+c),0,True)
            if len(w)>=24:
                u=w.start+(len(w)-24)//2
                register('P',range(u,u+24),8,True)
            if int(r['next']):
                third=b[n+2][voice]
                successors[key]=h+'-'+r['voice'][0]+str(n+1)
                assert successors[key] in joins
                register('RR',list(left[-6:])+list(right)+list(third[:6]),6,True)
                register('CC',list(third[-6:])+list(right)+list(left[:6]),6,True)
    assert len(specs)==4*len(joins)+2*len(successors)+sum(tag=='P' for key,tag in same)
    return specs,index,same,successors


def find(raw,specs,index,same):
    rows=[]
    check=set()
    copies=defaultdict(set)
    for h,f,s,at in inventory(raw):
        for start in range(len(s)-7):
            for uid in index.get(tuple(s[start:start+8]),()):
                key,kind=uid
                z,cut,full=specs[uid]
                if full:
                    if s[start:start+len(z)]!=z:continue
                    u,v=start,start+len(z)
                    if kind=='S':copies[key].add(f)
                else:
                    u,v=start,start+8
                    while u>0 and start-u<cut-4 and s[u-1]==z[cut-5-(start-u)]:u-=1
                    while v<len(s) and cut+v-(start+4)<len(z) and s[v]==z[cut+v-(start+4)]:v+=1
                if same.get(uid)==(h,at[u]):check.add(uid)
                before=cut if full else start+4-u
                rows.append(dict(key=key,kind=kind,host=h,family=f,first=at[u],last=at[v-1],
                                 left=before,right=v-u-before,total=v-u,
                                 gap_after=at[u+before-1] if before else ''))
    assert check==set(same),sorted(set(same)-check)[:5]
    return rows,copies


def summarize(joins,hits,copies,successors,specs):
    scored=defaultdict(set)
    out=[]
    for hit in hits:
        key=hit['key']
        r=joins[key]
        f=hit['family']
        hit['voice']=r['voice']
        same=r['family']==f
        assert not same or f in copies[key]
        hit['relationship']='source' if same else ('parallel' if f in copies[key] else 'other')
        for n in [4,6,8]:
            if hit['kind'] not in ('R','C','I') and n!=4:continue
            if hit['kind'] in ('R','C','I') and min(hit['left'],hit['right'])<n:continue
            for rel in ['all',hit['relationship']]:scored[key,hit['kind'],n,rel].add(f)
    for voice in ['quoted','letter']:
        sel={k:r for k,r in joins.items() if r['voice']==voice}
        for kind in ['R','C','I','RR','CC','P','R+R','C+C','I+I','S']:
            twin='+' in kind
            eligible={k for k in sel if (k in successors if twin else (k,kind) in specs)}
            for n in ([4,6,8] if len(kind)==1 and kind in ('R','C','I') or twin else [4]):
                for rel in ['all','source','parallel','other']:
                    def hosts(k):
                        if twin:
                            y=successors[k]
                            return scored[k,kind[0],n,rel]&scored[y,kind[0],n,rel]
                        if len(kind)==2 and rel=='other':
                            return scored[k,kind,n,rel]-copies[successors[k]]
                        return scored[k,kind,n,rel]
                    take={k for k in eligible if hosts(k)}
                    out.append(dict(voice=voice,kind=kind,min_arm=n if twin or kind in ('R','C','I') else '',
                        host=rel,n=len(eligible),origins=len({sel[k]['family'] for k in eligible}),
                        joins=len(take),families=len({sel[k]['family'] for k in take}),
                        destinations=len({f for k in take for f in hosts(k)}),
                        links=sum(len(hosts(k)) for k in take)))
    return out


def main(raw,out):
    joins={r['key']:r for r in read(out/'joins.csv') if r['status']=='usable' and r['id'].startswith('BH')}
    specs,index,same,successors=prepare(joins,raw)
    hits,copies=find(raw,specs,index,same)
    for key,r in joins.items():assert r['family'] in copies[key]
    totals=summarize(joins,hits,copies,successors,specs)
    for name,data in [('continuity',hits),('host-counts',totals)]:
        write(out/(name+'.csv'),' '.join(data[0]),data)
    print(len(joins),len(successors),len(same),len(hits))
    print(Counter((r['kind'],r['relationship']) for r in hits))


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
