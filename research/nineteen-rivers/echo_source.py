"""Comparison of the paired forms with their possible literary setting.
python3 -B echo_source.py RAW PREPARED QURAN_JSON OUT
Word offsets are one-based. Companion offsets use the prepare.py encoding.
"""
from pathlib import Path
import json, re, sys
from collections import Counter,defaultdict
from itertools import accumulate
from bisect import bisect_right
from hashlib import sha256
from three_names import SPECIAL,window,index,table,targets
from springs import read,write,fold,corpora
from positions import raw_text

HERE=Path(__file__).resolve().parent


def scripture(q):
    data=json.loads(q.read_text())
    keys=read(HERE/'echo-keys.csv')
    assert len(keys)==26
    queries=defaultdict(list)
    for m,key in enumerate(keys,1):
        for which in ('last_subject','first_subject'):
            s=fold(key[which]).removeprefix('ال')
            if not s:continue
            for a in ('','ال'):
                for f in ('','و','ف'):
                    queries[f+a+s].append((m,key,which))
    for ch in data:
        for v in ch['verses']:
            w=[fold(t) for t in v['text'].split() if fold(t)]
            label=dict(sura=ch['id'],verse=v['id'])
            for i,x in enumerate(w):
                for m,r,which in queries.get(x,()):
                    for j,y in enumerate(w):
                        if i==j:continue
                        for base in filter(None,[r['letters'],r['alternative']]):
                            if len(y)<=len(base)+4 and re.search('.*'.join(base),y):
                                yield dict(member=m,test=which,**label,noun=i+1,verb=j+1,
                                     order=int(i<j),first=x,second=y,letters=base,
                                     literal=int(base in y))
                                break
                for m in range(22,27):
                    r=keys[m-1]
                    if x==r['note'] or (x.startswith(('و','ف')) and x[1:]==r['note']):
                        yield dict(member=m,test='speech',**label,noun='',verb=i+1,
                                 order='',first='',second=x,letters=r['letters'],literal=1)


def search(w,where,items):
    t=''.join(w)
    starts=list(accumulate(map(len,w),initial=0))
    for kind,unit,word in items:
        j=t.find(word)
        while j>=0:
            i=bisect_right(starts,j)-1
            end=bisect_right(starts,j+len(word)-1)-1
            p,k=where[i]
            yield dict(test=kind,unit=unit,start=i+1,stop=end+1,paragraph_or_page=p,
                   index=k,edges=int(starts[i]==j and starts[end+1]==j+len(word)),
                   letters=len(word))
            j=t.find(word,j+1)


def items(raw,out):
    a=raw_text(raw,SPECIAL)
    for p in (1,2):
        w=list(map(fold,a[p]))
        for i in range(len(w)-3):
            yield 'four',f'{p}.{i+1}',''.join(w[i:i+4])
    pairs=read(out/'echo-series.csv')
    for i,r in enumerate(pairs):
        j,k=int(r['left'])-1,int(r['right'])
        yield 'pair',i+1,''.join(w[j:k])
        if i+1<len(pairs):
            yield 'two',i+1,''.join(w[j:int(pairs[i+1]['right'])])
    for i,j in [(104,107),(109,112),(114,116),(104,114),(114,128)]:
        yield 'turn',f'{i}-{j}',''.join(w[i-1:j])


def cross(w,where,keys):
    for conj in [0,1]:
        for (unit,mode,k),z in window(w,keys,conj):
            if where[z[0][0]][0]==where[z[-1][0]][0]:continue
            yield dict(unit=unit,mode=mode,conj=conj,order=''.join(str(j) for i,j in z),
                  positions=' '.join('%s.%s'%where[i] for i,j in z),
                  width=z[-1][0]-z[0][0]+1)


def run(raw,prep,q,out):
    print('scripture',sha256(q.read_bytes()).hexdigest())
    verse=list(scripture(q))
    write(out/'echo-verses.csv',' '.join(verse[0]),verse)
    print('verses',Counter(r['test'] for r in verse),Counter(r['sura'] for r in verse))
    for v in verse:print(*v.values())
    targets_here=list(items(raw,out))
    names=index(targets(list(table(raw))))
    coords=defaultdict(list)
    for r in read(prep/'coordinates.tsv'):
        coords[r['witness']].append((int(r['word_offset']),int(r['page']),int(r['paragraph'])))
    hits=[]
    choices=[]
    check=Counter()
    for group,h,w,ref in corpora(raw,prep):
        if ref is None:
            ref=[None]*len(w)
            for i,(j,page,p) in enumerate(coords[h]):
                stop=coords[h][i+1][0] if i+1<len(coords[h]) else len(w)
                ref[j:stop]=[(page,p)]*(stop-j)
            assert all(x is not None for x in ref)
        else:
            for r in cross(w,ref,names):
                choices.append(dict(work=h,**r))
        check[group]+=len(w)
        for r in search(w,ref,targets_here):
            hits.append(dict(group=group,work=h,**r))
    print(check,'cross',len(choices))
    print(Counter((r['group'],r['test'],r['edges']) for r in hits if r['work']!=SPECIAL))
    print('pairs, dual, outside',[(r['work'],r['unit'],r['start']) for r in hits
           if r['work']!=SPECIAL and r['test']!='four'][:35])
    assert all(any(r['test']==k and r['unit']==u and r['work']==SPECIAL and
                   r['edges'] and r['letters']==len(t) for r in hits) for k,u,t in targets_here)
    write(out/'echo-parallels.csv',' '.join(hits[0]),hits)
    write(out/'choices-break.csv','work unit mode conj order positions width',choices)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
