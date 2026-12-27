"""Reconcile locked ratings and parallel texts with catalog dates and routes.
python3 -B physician_results.py COLLECTION BRL_XHTML PRIVATE OUT
"""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import csv,re,sys
from physician import inv,base,meta,locations,save,digits
from physician_overlap import official,stream,lines,index,match

def read(dir,kind):
    return list(csv.DictReader((dir/f'physician-{kind}.csv').open()))

def byid(dir,kind):
    rows=read(dir,kind)
    d={r['id']:r for r in rows}
    assert len(d)==len(rows)
    return d

def compose(collection,brl,private,out):
    records=base(collection)
    cards=byid(out,'cards')
    assert cards==byid(private,'cards')
    key=byid(private,'key')
    votes=byid(out,'votes')
    assert set(cards)==set(key)==set(votes)
    data={r['work']:r for r in read(private,'records')}
    titles=read(private,'sites')
    save(out/'physician-records.csv',list(data.values()))
    save(out/'physician-sites.csv',titles)
    save(out/'physician-key.csv',list(key.values()))
    assert len(data)==494 and len(cards)==245 and len(titles)==6044
    assert all(r['sha256']==key[k]['sha256'] for k,r in cards.items())
    assert sum(r['Claude_Code']==r['Codex'] for r in votes.values())==226
    print('named doctors, titles and similar strings',Counter(r['type'] for r in titles))
    print('works',len({r['work']for r in titles}))
    for sense in ('notice','same_route'):
        a=[r for r in key.values()if r['reason']==sense]
        print(sense,len(a),len({z['work']for z in a}))
    for n in ('Claude_Code','Codex'):
        assert not any(r[n].startswith('YY')for r in votes.values())
    for i,tag in enumerate(('answer','pair','wait')):
        print(tag,Counter((v['Claude_Code'][i],v['Codex'][i])for v in votes.values()))
        for k,v in votes.items():
            if v['Claude_Code'][i]==v['Codex'][i]=='Y':print(k,key[k]['work'],v['Claude_Code'],v['Codex'])
    for n in ('cut-cards','cut-votes','cut-key'):
        assert len(byid(out,n))==13
    answers=byid(out,'cut-votes');truth=byid(out,'cut-key')
    for who in ('Claude_Code','Codex'):
        for condition in ('intact','splice','parallel'):
            z=[abs(int(answers[k][who])-int(r['cut']))for k,r in truth.items()if r['condition']==condition]
            print(who,condition,len(z),'exact',z.count(0),'within three',sum(d<=3 for d in z))

    route=lambda r:r['Recipient'].startswith('Muhammad Mustafa Baghdadi')
    # Keep the original wide flag in records.csv. Reconcile the wife entry separately.
    catalog={p:meta(r) for p,r in records.items()}
    days=Counter(r['AH']for r in catalog.values() if r['AH'])
    print('2 and 3 Ramadan',days['1298-09-02'],days['1298-09-03'])
    assert {p for p,r in catalog.items()if r['recipient']and not route(records[p])}=={'BH07911'}
    for group,pred in [
        ('window',lambda p,r:r['status']=='in'),
        ('possible',lambda p,r:r['status']in('possible','part')),
        ('route',lambda p,r:route(records[p])),
        ('register',lambda p,r:bool(r['register'])),
        ('301..341',lambda p,r:any(301<=int(re.match(r'\d+',s)[0])<=341 for s in r['register'].split())),
        ('1298',lambda p,r:int(data.get(p,{}).get('year')or 0)>0),
        ('month',lambda p,r:int(data.get(p,{}).get('month')or 0)>0)]:
        ids=[p for p,r in catalog.items()if pred(p,r)]
        print(group,len(ids),'missing',sum(data[p]['available']=='0'for p in ids),
              'route',sum(route(records[p])for p in ids),'in',sum(catalog[p]['status']=='in'for p in ids))
    print('unclassified dates',Counter(r['status']for r in catalog.values()))
    src={};reads=[];freq=Counter();pivot='BH00219'
    for p,r,raw in inv.records(collection,'BH'):
        if p in (pivot,'BH00200'):src[p]=lines(raw)
        w,ptr=stream(lines(raw))
        # Exact expressions. Recorded diagnostics supplement the exploratory plan.
        # Admit the prefixed conjunction in the recital verb.
        verbs=[i for i,x in enumerate(w)if 'انشد'in x]
        for label,phrase in [('Ahmad','من سمي باحمد'),('A-H','من سمي بالالف و الحاء')]:
            words=phrase.split()
            for i,x in enumerate(w):
                if x!='من' or w[i:i+len(words)]!=words:continue
                freq[label]+=1
                near=[t for t in verbs if abs(t-i)<=60]
                reads.append(dict(work=p,form=label,paragraph=ptr[i][0],word=ptr[i][1],
                    recital_offsets=' '.join(str(t-i)for t in near)))
                if near:freq[label+' near']+=1
    save(out/'physician-recital.csv',reads)
    print('expressions',freq,'near',[(q['work'],q['form'])for q in reads if q['recital_offsets']])
    src['BRL547']=official(brl)
    text,loc=stream(src[pivot])
    # Count disjoint positions with a length-12 parallel, not overlapping phrases.
    ii=index(text);hits={}
    for k in ('BRL547','BH00200'):
        array,_=stream(src[k])
        segments,starts,_=match(text,ii,array)
        hits[k]={j for l,i,_ in segments for j in range(i,i+l)}
        print(k,len(starts),len(hits[k]),loc[min(hits[k])],loc[max(hits[k])])
    assert not hits['BRL547']&hits['BH00200']
    a,b,c=[inv.normalize(dict(src[p])[pos]).split() for p,pos in
           [(pivot,'18'),('BRL547','973380569'),('BH00200','3')]]
    assert len(a)==174 and b[-101:-1]==a[:100] and b[-1]=='انتهي'
    assert a[105:]==c[27:] and len(c)==96
    clean=lambda z:''.join(z).replace('\u0674','')
    assert clean(a[100:])==clean(c[23:])
    print('letter agreement',len(clean(a[100:])), 'first half location',len(b)-100,len(b)-1)
if __name__=='__main__':compose(*map(Path,sys.argv[1:]))
