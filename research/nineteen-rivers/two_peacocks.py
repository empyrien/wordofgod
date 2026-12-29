"""All 24 actions and all four birds. See two-peacocks-plan.md.
python3 -B two_peacocks.py RAW PREPARED OUT
Positions start at 1, except the companion paragraph index.
"""
from collections import Counter,defaultdict
import itertools,sys
from pathlib import Path
from bisect import bisect_right
from positions import raw_text
from springs import read,write,fold,corpora

SERMON='BH00181'
SERIES='BH11741'
SONG='BH02531'
FAMOUS='BH04736'
ANCHORS={SERMON,SERIES}
LETTERS=('','و','ف')
PARTS={'ديك':'R','غراب':'C','طاووس':'P','طاوس':'P','حمامة':'D','ورقاء':'D'}
FOCUS={15,16,18,21}


def clauses(raw):
    w=list(map(fold,raw_text(raw,SERMON)[22]))
    for j in range(1,25):
        off=(j-1)*6
        body=w[off:off+6+2*(j==24)]
        assert body[:2]==['الا','ان'] and body[-2]=='قد'
        assert body[-1].startswith('است') and len(body[-1])==6,body
        s=body[-1][3:]
        alt=s[:2] if s[1]==s[2] else s
        yield dict(row=j,subject=body[2],qualifier=body[3],long=body[-1],base=s,
              first=s+'ا',second='ت'+s+'ا',short=alt+'ا',additional='ت'+alt+'ا')


def articles(s):
    for x in (s,)+(('طاوس',) if s=='طاووس' else ()):
        for c in LETTERS:
            yield c+x
            yield c+'ال'+x


def dictionaries(z):
    subjects=defaultdict(set)
    predicates=defaultdict(dict)
    for r in z:
        j=r['row']
        for spelling in articles(r['subject']):subjects[spelling].add(j)
        for name in ('long','first','second','short','additional'):
            for c in LETTERS:
                predicates[c+r[name]].setdefault(j,int(name in ('short','additional')))
    birds={x:code for t,code in PARTS.items() for x in articles(t)}
    assert predicates['كفا']=={15:1} and predicates['ودفا']=={16:1}
    assert predicates['استشهق']=={18:0} and predicates['تشهقا']=={18:0}
    assert subjects['الطاوس']==subjects['وطاووس']=={18}
    return subjects,predicates,birds


def positions(prep):
    coords=defaultdict(list)
    for r in read(prep/'coordinates.tsv'):
        coords[r['witness']].append((int(r['word_offset']),int(r['page']),int(r['paragraph'])))
    return coords


def reference(h,at,coords,i):
    if at is not None:return '.'.join(map(str,at[i]))
    a=coords[h]
    ix=bisect_right(a,(i,10**9,10**9))-1
    assert ix>=0
    return '.'.join(map(str,a[ix][1:]))


def visits(spots,distance):
    for a,(i,*other) in enumerate(spots):
        for b in range(a+1,len(spots)):
            diff=spots[b][0]-i
            if diff>distance:break
            if diff:yield a,b


def compare(w,subject,predicate,birds,ref):
    actions=[]
    animals=[]
    for i,x in enumerate(w):
        if x in birds:animals.append((i,birds[x]))
        if x not in predicate:continue
        for j,weak in predicate[x].items():
            actions.append((i,j,weak))
            if j in FOCUS:
                yield 'terms',dict(member=j,short=weak,pos=i+1,ref=ref(i),term=x)
            for q in range(max(0,i-4),min(len(w),i+5)):
                if q==i:continue
                for k in sorted(subject.get(w[q],())):
                    yield 'assigned',dict(noun=k,action=j,short=weak,left=q+1,right=i+1,
                             ref=ref(q),other=ref(i),subject=w[q],word=x,same=int(k==j))
    follow=defaultdict(list)
    for k,l in visits(actions,12):
        i,s,weak=actions[k]
        j,t,other=actions[l]
        if s==t:continue
        follow[k].append(l)
        yield 'links',dict(a=s,b=t,first=i+1,last=j+1,ref=ref(i),other=ref(j),term=w[i],after=w[j],
                     short=max(weak,other),step=t-s,consecutive=int(abs(t-s)==1))
    for k in list(follow):
        i,s,x=actions[k]
        for l in follow[k]:
            j,t,y=actions[l]
            for m in follow.get(l,()):
                q,u,z=actions[m]
                if u==s:continue
                yield 'triples',dict(a=s,b=t,c=u,first=i+1,middle=j+1,last=q+1,ref=ref(i),
                     short=max(x,y,z),across=int(t-s==u-t and abs(t-s)==1),
                     forecast=int(s==15 and t==16 and u in (17,18)))
    for k,l in visits(animals,100):
        i,s=animals[k]
        j,t=animals[l]
        if s==t:continue
        section=animals[k:l+1]
        yield 'birds',dict(order=''.join(x for _,x in section),distinct=len({x for _,x in section}),
                first=i+1,last=j+1,ref=ref(i),other=ref(j),width=j-i+1,
                positions=' '.join(str(p+1) for p,_ in section),
                forms=' '.join(w[p] for p,_ in section))


def run(raw,prep,out):
    rows=list(clauses(raw))
    queries=dictionaries(rows)
    coords=positions(prep)
    family={r['pin']:r['family'] for r in read(raw/'records.csv')}
    omit={family[x] for x in ANCHORS}
    data=defaultdict(list)
    n=Counter()
    sample=Counter()
    for group,h,w,where in corpora(raw,prep):
        code='MS' if group=='companion' else h[:2]
        if not w:continue
        book=family.get(h,h)
        base=dict(author=code,work=h,family=book,motive=int(book in omit))
        ref=lambda i:reference(h,where,coords,i)
        n[code]+=1
        for kind,row in compare(w,*queries,ref):
            data[kind].append(dict(**base,**row))
            if kind=='assigned':
                for short in range(row['short'],2):
                    sample[code,row['noun'],row['action'],short]+=1
    matrix=[dict(noun=i,action=j,same=int(i==j),allows_short=u,**{
              a:sample[a,i,j,u] for a in ('BH','BB','AB','MS')})
            for i in range(1,25) for j in range(1,25) for u in range(2)]
    print('works',n)
    data['matrix']=matrix
    data['rows']=rows
    for name,items in data.items():
        print(name,len(items))
        write(out/('plumes-'+name+'.csv'),' '.join(items[0]),items)
    assert any(r['work']==SERIES and r['a']==15 and r['b']==16 and r['short'] for r in data['links'])
    assert {SERMON,SERIES}<={r['work'] for r in data['assigned'] if r['noun']==r['action']==18}
    print('outside both',sum(r['forecast'] and not r['motive'] for r in data['triples']),
           [r['work'] for r in data['assigned'] if r['noun']==r['action']==18 and not r['motive']])
    print('ordered and reverse', Counter((r['a'],r['b'],r['short']) for r in data['links']
               if not r['motive'] and r['consecutive']))
    print('identical',Counter((r['author'],r['action']) for r in data['assigned']
               if not r['motive'] and r['same']))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
