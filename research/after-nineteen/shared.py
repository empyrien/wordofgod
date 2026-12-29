"""Shared language control. No original text in the exported tables.
python3 -B shared.py RAW DOCS PRIVATE OUTPUT
"""
from stream import (HERE,alphabet,records,words,representatives,select,samples,write,
                    Counter,defaultdict,Random,sha256,Path,csv,sys,json)
from itertools import product
from bisect import bisect_right
from math import prod
import re

HOST='BB00008'
SECOND='BB00010'


def table(file):
    with file.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))


def hashstr(s):return sha256(s.encode('utf8')).hexdigest()


def comparison(w,ix,f):
    center=ix[27:31]
    places=[ix[i-1] for i in [25,26,27,32]]
    bags=[[j for j in ix if w[j-1]==w[q-1] and j not in center] for q in places]
    sets={}
    counts={}
    for kind in ('ordered','free'):
        out={}
        n=article=0
        for a,b,c,d in product(*bags):
            pos=(a,b,c,*center,d)
            if len(set(pos))!=8 or (kind=='ordered' and sorted(pos)!=list(pos)):continue
            n+=1
            article+=int(all(f[w[i]].startswith('ال') for i in pos[:3]))
            out.setdefault(tuple(w[i] for i in pos),pos)
        sets[kind]=out
        counts[kind]=dict(bag_sizes=list(map(len,bags)),choices=n,definite=article,distinct=len(out),
                          distinct_definite=sum(all(f[i].startswith('ال') for i in q[:3]) for q in out))
    truth=tuple(ix[24:32])
    known={tuple(w[t] for t in truth)}
    chosen=[('observed',truth)]
    for kind,options in sets.items():
        items=list(options.items())
        Random('attached-control19-'+kind).shuffle(items)
        for tokens,pos in items:
            if len(chosen)>=32:break
            if tokens not in known:
                known.add(tokens)
                chosen.append((kind,pos))
    return counts,chosen


def prepare(raw):
    v,f=alphabet(raw)
    h,_,_,b,w=next(q for q in records(raw,('BB',)) if q[0]==HOST)
    ix,x,alt=select(v,w)
    scored=[r for r in table(HERE/'stream/windows.csv') if r['work']==h]
    assert {r['kind']:int(r['start']) for r in scored}['actual']==25
    counts,chosen=comparison(w,ix,f)
    # Each control starts at the first of the four varying hits and separately within the fixed block.
    for i in [24,25,26,27,28,29,30,31]:
        pos=list(range(ix[i],ix[i]+8))
        chosen.append(('intact',tuple(pos)))
        Random('fixed-calibration19-'+str(i)).shuffle(pos)
        chosen.append(('scrambled',tuple(pos)))
    return w,ix,alt,v,f,scored,counts,chosen


def packets(chosen,ws):
    for j in 'AB':
        order=list(chosen)
        Random('eight-words-19-'+j).shuffle(order)
        for i,(kind,pos) in enumerate(order):
            key=hashstr(f'core-19|{j}|{i}')[:8]
            line=key+'  '+' '.join(ws[k][2] for k in pos)
            yield [j,key,kind,' '.join(str(t+1) for t in pos),hashstr(line)],line


def inventory(raw,v,seq):
    representatives_set=representatives(raw)
    tail=tuple(seq)
    counts=defaultdict(Counter)
    first=defaultdict(list)
    for h,fam,lang,b,w in records(raw,('BB','BH','AB')):
        if h in representatives_set:
            ix=[j+1 for j,t in enumerate(w[:-1]) if v[t]==19]
            c=counts[h[:2]]
            c['windows']+=max(0,len(ix)-7)
            c['cluster']+=sum(any(ix[j+3]-ix[j]<=60 for j in range(k,k+5)) for k in range(len(ix)-7))
        starts=defaultdict(list)
        for i,t in enumerate(tail):starts[t].append(i)
        for j,x in enumerate(w):
            for i in starts.get(x,()):
                for k in range(1,min(len(w)-j,len(tail)-i)+1):
                    if w[j+k-1]!=tail[i+k-1]:break
                    q=(i+1,i+k)
                    if not first[q]:first[q]=[h,j+1,0]
                    first[q][2]+=1
    return counts,[[a,z,*first.get((a,z),['','',0])] for a in range(1,9) for z in range(a,9)]


def locations(raw,w,ix,alt,v,f,scored,forms):
    rows=[]
    def put(h,k,n,j):
        p,u=wordforms[j][:2]
        rows.append([h,k,n,j,j+1,p,u,seq[j-1],v[seq[j-1]],seq[j]])
    wordforms=forms[HOST]
    seq=w
    by=samples(HOST,w,ix,alt)
    for r in scored:
        k=r['kind']
        start=int(r['start'])-1
        for idx in range(start,min(len(ix),start+18)):put(HOST,k,idx+1,by[k][idx])
    wordforms=forms[SECOND]
    seq=next(x[-1] for x in records(raw,('BB',)) if x[0]==SECOND)
    text=''.join(f[i] for i in seq)
    q='وافترقابالجسد'
    assert text.count(q)==1
    n=text.index(q)
    at,_,_=select(v,seq)
    for index,j in enumerate(at,1):
        offset=sum(len(f[t]) for t in seq[:j])
        if n-110<=offset<=n+235:put(SECOND,'parallel',index,j)
    return rows


def companion(docs,v,f):
    sys.path.insert(0,str(HERE.parent/'notice-order'))
    import material
    from typed import paras
    sys.path.insert(0,str(HERE.parent/'blind'))
    from predict import normalize
    path=docs/'typed69.doc'
    assert sha256(path.read_bytes()).hexdigest()=='493029257a75b0bfd6a7ce4a0016375e84e3241b46e00bbd3e14b91b31c7a939'
    pp=paras(path.with_suffix('.docx'))
    idmap={t:i for i,t in enumerate(f)}
    letters='ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
    ab={c:(i%9+1)*10**(i//9) for i,c in enumerate(letters)}
    ab.update({'ء':1,'ة':5,'پ':2,'چ':3,'ژ':7,'گ':20,'ؤ':6,'ئ':10,'\u0674':1})
    # Collect from the preceding to the subsequent page containing the relevant passage.
    assert len(pp)==7472
    rows=[]
    for a,b in [(1766,1778),(3387,3519)]:
        tokens=[(i,j,t) for i in range(a,b) for j,t in enumerate(normalize(pp[i]).split(),1)]
        for (i,j,t),(l,m,u) in zip(tokens,tokens[1:]):
            if sum(ab.get(c,99999) for c in t)==19:
                rows.append([i,j,idmap.get(t,''),l,m,idmap.get(u,''),hashstr(u)])
    return rows


def main(raw,docs,private,out):
    w,ix,alt,v,f,scored,counts,chosen=prepare(raw)
    forms=words(raw,{HOST,SECOND})
    assert len(forms[HOST])==len(w)
    dense,phrases=inventory(raw,v,[w[j] for j in ix[24:32]])
    loc=locations(raw,w,ix,alt,v,f,scored,forms)
    comp=companion(docs,v,f)
    private.mkdir()
    keys=[]
    lines=defaultdict(list)
    for r,line in packets(chosen,forms[HOST]):
        keys.append(r)
        lines[r[0]].append(line)
    for j,l in lines.items():(private/(j+'.txt')).write_text('\n'.join(l)+'\n')
    write(private,'key','judge key type one_based_words sha256',keys)
    out.mkdir()
    write(out,'phrases','first last first_work first_word occurrences',phrases)
    write(out,'locations','work kind hit previous_word word paragraph local_word previous_id value successor_id',loc)
    write(out,'companion','doc_paragraph token marker next_paragraph next_token successor_id successor_hash',comp)
    data=dict(space=counts,cluster=dense,lines=len(chosen))
    print(data)
    (out/'summary.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*(Path(p) for p in sys.argv[1:]))
