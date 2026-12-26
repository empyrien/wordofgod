"""Original word positions. No coincident matches across two works.
python3 -B stages.py RAW PREP OLDER_TSV OUT [QURAN_JSON] [control]
"""
from short_promise import all_books,write,Path,sys,Counter,defaultdict,re
from itertools import product


def terms(s):
    return {v+p+a+b for a in s.split() for b in ('','ا') for v in ('','و','ف')
            for p in ('','ال','ب','بال','ك','كال','ل','لل')}


SIMPLE={'drop':'نطفه','clot':'علقه','morsel':'مضغه','bones':'عظم عظام عظمها عظاما',
        'flesh':'لحم لحما','creation':'خلق','another':'اخر','sun':'شمس',
        'power':'قدر يقدر قادر قدير اقتدار قدره قدرته مقتدر يقدرن تقدر ليقدر ليقدرن',
        'degree':'درجه درجات درايج درائج درايجه درايجها درائجه درائجها درجهها درجاتها مراتب مرتبه مراتبها رتب رتبه اطوار طور مراحل مرحله مقامات مقام',
        'time':'حين طرف بصر لمح طرفه الحين'}
LEX=defaultdict(list)
for k,vals in SIMPLE.items():
    for word in terms(vals):
        LEX[word].append(k)

# Keep the narrower definitions in separate columns.
LITTIME={'حين','الحين','طرف','الطرف','البصر','لمح','اللمح'}
STRICT=terms('درجه درجات درايج درائج درايجه درايجها درائجه درائجها مراتب مرتبه مراتبها اطوار مراحل مرحله')


def classify(w):
    d=defaultdict(list)
    for i,t in enumerate(w):
        for k in LEX.get(t,()):d[k].append(i)
    for c in d['creation']:
        for a in d['another']:
            if 0<a-c<=3:d['new'].append(c);break
    return d


def run(raw,prep,old,out,q=Path('.work/quran.json'),mode=None):
    assert mode is None or str(mode)=='control'
    stem='retest' if mode else 'stages'
    rows=defaultdict(list)
    totals=defaultdict(Counter)
    for meta,w,ref in all_books(raw,prep,old,q):
        values={k:meta[k] for k in ('author','work','family')}
        code,h,f=values.values()
        totals[code]['works']+=1
        totals[code]['tokens']+=len(w)
        if not any('نطف' in t or 'مضغ' in t for t in w):continue
        w=[s.replace('ة','ه') for s in w]
        if mode and code=='QU':w=[x.replace('ءاخر','اخر') for x in w]
        d=classify(w)
        counts=totals[code]
        tags=['drop','clot','morsel','bones','flesh','new','sun','time','power','degree']
        for k in tags:counts[k]+=len(d[k])
        paths=defaultdict(list)
        for j in d['drop']:
            def parts(key):return [i for i in d[key] if abs(j-i)<=100]
            def local(i):return ' '.join(str(k-j)for k in parts(i))
            sun=[k for k in d['sun']if j-250<=k<j]
            rows['drops'].append(dict(**values,word=j+1,at=ref(j),earlier=' '.join(str(t-j)for t in sun),
                **{k:local(k)for k in tags}))
            for kind,keys in [('stages',['clot','morsel','new']),('instant',['time','power','degree'])]:
                best={}
                for z in product(*(parts(k) for k in keys)):
                    u=(j,)+z
                    if max(u)-min(u)>100 or len(set(u))<4:continue
                    if mode and kind=='stages':
                        other=next(a for a in d['another'] if 0<a-u[3]<=3)
                        if max(max(u),other)-min(u)>100:continue
                    direction=1 if tuple(sorted(u))==u else -1 if tuple(sorted(u,reverse=True))==u else 0
                    strict=kind=='stages' or (w[u[-1]] in STRICT and
                         w[u[1]].lstrip('وفب') in LITTIME)
                    key=direction,strict
                    val=max(u)-min(u),u
                    if key not in best or val<best[key]:best[key]=val
                for (direction,strict),(span,u) in sorted(best.items()):
                    item=dict(**values,at=ref(j),kind=kind,direction=direction,strict=int(strict),span=span,
                        before=int(bool(sun)),positions=' '.join(str(x+1)for x in u),
                        words=' '.join(w[x] for x in u),refs=' '.join(str(ref(x))for x in u))
                    rows['hits'].append(item)
                    paths[kind].append((item,u))
        for a,b in product(paths['stages'],paths['instant']):
            x,s=a;y,t=b
            if x['direction']*y['direction']!=1:continue
            if max(s+t)-min(s+t)>300:continue
            rows['both'].append(dict(**values,first=x['at'],other=y['at'],direction=x['direction'],
                gap=t[0]-s[0],strict=y['strict'],span=max(s+t)-min(s+t)))
        for i in d['clot']:
            for j in d['morsel']:
                if abs(i-j)>100:continue
                span=range(max(0,i-100),min(len(w),i+101))
                rows['two'].append(dict(**values,first=ref(i),other=ref(j),at=i+1,after=j-i,
                      **{k:' '.join(str(x-i) for x in d[k] if x in span)
                         for k in ['drop','bones','flesh','new','sun']}))
    rows['totals']=[dict(author=k,**c)for k,c in sorted(totals.items())]
    for k,v in rows.items():
        print(k,len(v));write(out/(stem+'-'+k+'.csv'),' '.join(v[0]),v)
    print(Counter((r['kind'],r['direction'],r['author'])for r in rows['hits']))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
