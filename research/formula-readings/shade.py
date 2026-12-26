"""Count the two shadow forms and possible antecedents without emendation.
python3 -B shade.py RAW PREP OLDER_TSV OUT QURAN
"""
from marks import NAMES,sys,Path,Counter,write,json
from short_promise import all_books
from cry import read
from collections import defaultdict
import re

TERMS={'نقطة':'point','نقطه':'point','حرف':'letter','حروف':'plural'}
PREP={'في','ب','تحت'}
JOIN={'من','ومن','فمن'}
CUE={c+a+t:k for k0 in ('','و','ف') for a in ('','ال')
     for t,k in TERMS.items() for c in (k0,k0+'ب',k0+'ل',k0+'ك')}
CUE.update({c+'لل'+t:k for c in ('','و','ف')for t,k in TERMS.items()})
SHADOW={c+p+'ظل'+s:('f' if s=='ها' else 'm') for c in ('','و','ف')for p in PREP for s in ('ه','ها')}
DETACHED={c+p for c in ('','و','ف') for p in PREP}
BARE={'ظله':'m','ظلها':'f'}


def find(w,ref):
    key=lambda i: str(ref(i)).split('.')[0]
    for i,x in enumerate(w):
        if x in SHADOW:gender=SHADOW[x];spelling=x
        elif x in BARE and i and w[i-1] in DETACHED and key(i-1)==key(i):
            gender=BARE[x];spelling=w[i-1]+' '+x
        else:continue
        places=[j for j in range(max(0,i-12),i) if w[j] in CUE and key(j)==key(i)]
        j=places[-1] if places else -1
        kind=CUE[w[j]] if places else 'none'
        label=NAMES.get(w[j+1],'') if kind=='letter' and j+1<i else ''
        # Same word for the Point may also be introduced with حرف.
        named=next((NAMES[w[p+1]]for p in places[::-1] if CUE[w[p]]=='letter'
                   and p+1<i and w[p+1] in NAMES),'')
        same=i>=3 and w[i-3] in JOIN and w[i-2:i]==['يستظل','في'] and x in BARE
        yield dict(index=i+1,pos=ref(i),gender=gender,spelling=spelling,
            kind=kind,cue=w[j] if places else '',distance=i-j if places else '',
            following=label,named=named,full=int(same),agreement={'point':'f','letter':'m'}.get(kind)==gender)


def test():
    for t,g,k,l in [
        ('على حرف النقطة و من يستظل في ظلها','f','point','*'),
        ('على حرف السين ومن يستظل في ظله','m','letter','س'),
        ('نقطه فيظله','m','point',''),
        ('الحروف بظلها','f','plural',''),
        ('في ظله','m','none','')]:
        u,=list(find(t.split(),lambda i:1))
        assert (u['gender'],u['kind'],u['named'])==(g,k,l)
    assert list(find('حرف السين في ظله'.split(),lambda i:i//2))[0]['kind']=='none'
    assert not list(find('في هذا ظله'.split(),lambda i:1))


def run(a,b,c,out,q):
    meta={r['pin']:r for r in read(a/'records.csv')}
    source=meta['BB00201']['family']
    seen=set(); seen0=set()
    found=[];full=[];families=defaultdict(Counter)
    for base,w,ref in all_books(a,b,c,q):
        h,au,f=[base[k]for k in ('work','author','family')]
        lang=meta[h]['lang'] if h in meta else 'other'
        if h in meta and lang not in ('ar','fa'):lang='mixed'
        ind=dict(author=au,work=h,family=f,language=lang)
        rows=[]
        for d in find(w,ref):
            key=(au,f)
            s=d['kind']
            include=int(s!='none' and key not in seen and f!=source)
            control=int(key not in seen0 and f!=source)
            if include:seen.add(key)
            if control:seen0.add(key)
            row=dict(**ind,**d,first=include,baseline=control)
            if include:families[au,lang,s][d['gender']]+=1
            if control:families[au,lang,'baseline'][d['gender']]+=1
            found.append(row)
            if row['full']:rows.append(row)
        # Exact inventories without paragraph breaks for the phrase search.
        raw=[(i+1,BARE[x])for i,x in enumerate(w) if x in BARE and i>=3 and w[i-3] in JOIN
             and w[i-2:i]==['يستظل','في']]
        if raw:
            ordered=''.join(s for i,s in raw)
            series=max([sum(1 for j,t in raw if i<j<=i+200 and t=='m') for i,s in raw if s=='f']or[0])
            news=''.join(d['named'] for d in rows)
            full.append(dict(**ind,count=len(raw),bounded=len(rows),f=ordered.count('f'),
                   m=ordered.count('m'),first=ref(raw[0][0]-1),last=ref(raw[-1][0]-1),
                   sequence=ordered,furthest=series,letters=news,literal=len(news.replace('*',''))))
    write(out/'shade-forms.csv',found)
    write(out/'shade-exact.csv',full)
    rates=[dict(author=a,lang=l,cue=k,works=r.total(),f=r['f'],m=r['m'])for (a,l,k),r in sorted(families.items())]
    write(out/'shade-counts.csv',rates)
    print(len(found),len(full),sum(q['count'] for q in full),
        [(r['work'],r['sequence'],r['letters'])for r in full if r['count']>=4])
    print([(r['author'],r['cue'],r['f'],r['m'])for r in rates if r['lang']=='ar'])


if __name__=='__main__':
    test()
    run(*map(Path,sys.argv[1:]))
