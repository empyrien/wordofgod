"""Look for a written ordering word between two figures and for sums.
python3 -B who_transfer.py COLLECTION PREP RAW OUT
One-based coordinates in PI. Zero-based paragraphs in the companions.
"""
from who import total,letters,token,Counter,Path,sys,read,write,digest
from collections import defaultdict
from functools import lru_cache
import re, csv

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'partial-inventory'))
from inventory import records,paragraphs
from typed import paras

PAGE=re.compile(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)')
N=re.compile(r'\d+')
TITLES={letters(t) for t in 'جناب آقا میرزا حضرت حاجی حاج سید شیخ ملا استاد مشهدی حکیم خانم ام اسم حضرت‌عالی آقای مسمی موسوم سمی یسمی المدعو یا'.split()}
lt=lru_cache(maxsize=100000)(letters)


def panels(folder,prep):
    for h,_,raw in records(folder,''):
        for p,line in enumerate(paragraphs(raw),1):yield h[:2],h,0,p,line
    with (prep/'witness-manifest.tsv').open()as f:
        for z in csv.DictReader(f,delimiter='\t'):
            h=z['witness'];page=0
            for p,line in enumerate(paras(Path(z['docx']))):
                m=PAGE.match(line)
                if m:
                    page=int(m[1]or m[2]);line=line[m.end():]
                yield 'typed',h,page,p,line


def cues(s):
    w=[lt(t)for t in s.split()[-4:]if lt(t)]
    if not w:return ''
    if w[-1]=='عدد' or w[-2:]==['عدد','الرب']:return 'number'
    if w[-1] in TITLES or w[-1][:1]in ('و','ب')and w[-1][1:] in TITLES:return 'title'
    return ''


def plain(s):
    # Allow only whitespace or punctuation between figures. Never elide a letter.
    return not any(c.isalpha() or c.isdecimal() for c in s)


def scan(line):
    found=list(N.finditer(line))
    if len(found)<2:return
    def valid(m):return len(m[0])<=4 and 1<=int(m[0])<=1999
    def make(a,b,kind,idx):
        left=line[:a.start()];right=line[b.end():]
        return dict(first=idx+1,before=cues(left),op=kind,
             pieces=' '.join(str(int(m[0]))for m in found[idx:]if m.end()<=b.end()),
             attached=int(bool(letters(left[-1:]+right[:1]))),
             bracket=int(bool(re.match(r'\s*\[',right))),
             context=digest(letters(left)[-60:]+'|'+letters(right)[:60]))
    for j,(a,b)in enumerate(zip(found,found[1:])):
        if not (valid(a) and valid(b)):continue
        gap=letters(line[a.end():b.start()])
        if gap in ('قبل','بعد'):
            yield make(a,b,{'قبل':'before','بعد':'after'}[gap],j)
    lo=0
    for j,b in enumerate(found):
        if j+1<len(found)and plain(line[b.end():found[j+1].start()]):continue
        group=found[lo:j+1]
        if len(group)>=2 and all(map(valid,group)):
            row=make(group[0],b,'pair' if len(group)==2 else 'long',lo)
            if len(group)==3:
                a,c,d=map(lambda v:int(v[0]),group)
                row['op']='three'
                if not row['attached']:
                    if a+c==d:row['op']='sum_last'
                    if c+d==a:row['op']='sum_first'
            yield row
        lo=j+1


def examples():
    def items(s):return [(x['op'],x['pieces'])for x in scan(s)]
    assert items('۷۴ قبل ١٢٨')==[('before','74 128')]
    assert items('۱۲۸ بعد ۷۴')==[('after','128 74')]
    assert items('۷۴ و ۱۲۸ ۲۰۲')==[('pair','128 202')]
    assert items('۷۴ ١٢٨ ۲۰۲')==[('sum_last','74 128 202')]
    assert items('۲۰۲ ١٢٨ ۷۴')==[('sum_first','202 128 74')]
    assert items('۱ ١ ٢ ۷۴')==[('long','1 1 2 74')]
    assert items('س۱ ١ ٢')==[('three','1 1 2')]
    assert items('٧٤ قبل كلمة ١٢٨')==[]


def sides(h,p,x):
    for j,t in enumerate(x[1:-1],1):
        if t not in ('قبل','بعد'):continue
        a=x[j-1];b=x[j+1]
        if not a or not b:continue
        shape=tuple(sorted((a,b))) in {tuple(sorted((u,v)))for u in ('علي','عليا')for v in ('محمد','نبيل')}
        v=total(a)+total(b)
        if shape or (t=='قبل'and v==202):
            yield dict(pin=h,p=p,middle=j+1,op=t,a=total(a),b=total(b),sum=v,listed=int(shape),
                       sha256=digest(a+' '+b))


def candidates(raw,sites,removed,out):
    goals=set();keys=[]
    for i,r in enumerate(sites):
        pair=list(map(int,r['pieces'].split()));k=r['op']
        if k=='before' or k=='sum_last':a,b=pair[:2]
        elif k=='sum_first':a,b=pair[1:]
        elif k=='after':b,a=pair
        else:continue
        keys.append((r,a,b));goals.add(a+b)
    known=defaultdict(lambda:defaultdict(set))
    prec=[];rsize=Counter()
    families={r['pin']:r['family']for r in read(raw/'records.csv')}
    counts=defaultdict(list)
    with (raw/'forms.tsv').open()as f:
        for line in f:
            if line[:2] not in ('BB','BH'):continue
            h,p,*w=line.split()
            vals=[token(t)for t in w]
            tokens=[t for t,n in vals]
            for u in sides(h,p,tokens):
                i=u['middle']-1
                u['call']=int(i>=2 and tokens[i-2]=='يا')
                u['family']=families[h]
                counts[h[:2],tokens[i-1],tokens[i],tokens[i+1]].append(u)
                prec.append(u)
            if (h,int(p)) in removed:continue
            rsize[h[:2]]+=1
            for (u,a),(v,b)in zip(vals,vals[1:]):
                if a>0 and b>0 and a+b in goals:
                    known[a+b][u,v].add(h)
    results=[]
    for r,a,b in keys:
        alltypes=[(u,v)for (u,v),pins in known[a+b].items()if pins-{r['source']}]
        pair=[(u,v)for u,v in alltypes if total(u)==a]
        rev=[(u,v)for u,v in alltypes if total(u)==b]
        results.append(dict(**r,a=a,b=b,total_types=len(alltypes),types=len(pair),reverse=len(rev),
            proposed=digest(' '.join(pair[0]))if len(pair)==1 else ''))
    # Supply an explicit empty table if all the manuscript numbers have dropped out.
    if results:write(out/'who-orders.csv',results)
    else:
        (out/'who-orders.csv').write_text(','.join([*sites[0],'a','b','total_types','types','reverse','proposed'])+'\n')
    forms=[]
    for (panel,x,t,y),rows in sorted(counts.items()):
        forms.append(dict(panel=panel,x=x,link=t,y=y,a=total(x),b=total(y),n=len(rows),
                          calls=sum(z['call']for z in rows),works=len({z['pin']for z in rows}),
                          families=len({z['family']for z in rows})))
    write(out/'who-words.csv',forms)
    write(out/'who-neighbours.csv',prec)
    print('Reference paragraphs',rsize,'word controls',Counter((r['pin'][:2],r['op'],r['listed'],r['sum'])for r in prec))
    return results


def run(folder,prep,raw,out):
    examples()
    sites=[];removed=set();length=Counter();doc=defaultdict(set);loc=Counter()
    for panel,h,page,p,line in panels(folder,prep):
        length[panel]+=1;doc[panel].add(h)
        if not N.search(line):continue
        loc[panel]+=1
        if panel!='typed':removed.add((h,p))
        for pos in scan(line):sites.append(dict(panel=panel,source=h,page=page,p=p,**pos))
    write(out/'who-figures.csv',sites)
    results=candidates(raw,sites,removed,out)
    table=[]
    for k in ('BB','BH','typed'):
        rs=[r for r in sites if r['panel']==k]
        pp=[r for r in rs if r['op']=='pair']
        counts=Counter(x['op']for x in rs)
        table.append(dict(panel=k,sources=len(doc[k]),paragraphs=length[k],numbered=loc[k],
            **{j:counts[j] for j in ('before','after','sum_last','sum_first','pair','three','long')},
            title=sum(r['before']=='title'for r in pp),number=sum(r['before']=='number'for r in pp),
            bracket=sum(r['bracket']for r in pp),
            proposals=sum(r['panel']==k and r['types']==1 for r in results)))
    write(out/'who-availability.csv',table)
    for row in table:print(row)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
