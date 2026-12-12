"""Trace every further quotation from the dispute and its adjacent Persian text."""
from quotations import *
from itertools import combinations

PORTIONS={
    'letter':(87,88),'next':(89,93),'second_ali':(94,96),'youth':(97,98),
    'fourth':(99,100),'continued':(101,107),'salamander':(109,109)
}
D=18


def search(texts,raw):
    parts={k:clean(''.join(raw['AB00005'][a-1:b])) for k,(a,b) in PORTIONS.items()}
    parts['letter']=parts['letter'].split(clean('مهر محمد علي'))[0]
    parts['persian']=clean(raw['BH09762'][3])
    parts['warning']=clean('اگر آنی از ظل امر منحرف شود معدوم صرف خواهد بود')
    parts['do_not_copy']=clean('این لوح مرقوم نگردد زیرا بعضی غلو خواهند نمود')
    assert parts['letter']==clean(''.join(raw['BH09762'][:3]))
    basic=lambda s:normalize(s).replace(' ','')
    excerpt=basic(''.join(raw['AB00005'][86:88])).split(basic('مهر محمد علي'))[0]
    assert excerpt==basic(''.join(raw['BH09762'][:3]))
    targets=defaultdict(list)
    for k,s in parts.items():
        for j in range(len(s)-D+1):targets[s[j:j+D]].append((k,j))
    matches=defaultdict(list)
    seen=defaultdict(set)
    for m,(t,_) in texts.items():
        for j in range(len(t)-D+1):
            w=t[j:j+D]
            if w in targets:
                seen[w].add(m)
                for k,i in targets[w]:
                    matches[k,m].append((i,j))
    rows=[]
    for (k,m),hits in sorted(matches.items()):
        if m=='AB00005' or (m=='AB00024' and k=='do_not_copy'):continue
        s,t=parts[k],texts[m][0]
        rare=[(i,j)for i,j in sorted(hits) if len(seen[s[i:i+D]])<=6]
        pairs=next(((i,j,a,b) for (i,j),(a,b)in combinations(rare,2)
                    if a-i>=D and b-j>=D and s[i:i+D]!=s[a:a+D]),None)
        spans=[]
        for i,j in hits:
            if min(i,j)>0 and s[i-1]==t[j-1]:continue
            n=D
            while i+n<len(s) and j+n<len(t) and s[i+n]==t[j+n]:n+=1
            spans.append([i+1,j+1,n,locate(texts[m],j)])
        longest=max(a[2]for a in spans)
        if pairs or longest>=36:
            rows.append(dict(fragment=k,pin=m,longest=longest,spans=spans,
                             rare_pair=[q+1 for q in pairs]if pairs else []))
    checks=[]
    for q in ('ذکر الله عبده علیا لیستقیم علی امر مولاه','ان یا عبد اسمع ندائی ثم انقطع عن نفسک و هواک'):
        checks.append(candidates(texts['BH03626'][0],clean(q)))
    print([(r['fragment'],r['pin'],r['longest'])for r in rows])
    print(len(texts),checks)
    return dict(lengths={k:len(v)for k,v in parts.items()},matches=rows,neighbor=checks)


if __name__=='__main__':
    a=cli()
    texts=prepare(a.collection)
    output('excerpts.json',search(texts,dict(load(a.collection,['BH09762','AB00005']))),a.write)
