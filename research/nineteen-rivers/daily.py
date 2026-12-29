"""Compare daily names with six comparison columns and leave each word in place.
python3 -B daily.py RAW OUTPUT [OPTIONAL_FOLDER_OF_SAVED_OCEAN_TABLES]
The latter may contain the five HTML files saved as ool-gates-{1..5}.html.
"""
from collections import Counter
from itertools import combinations_with_replacement
import html,re,sys
from paris import raw_text, Path, read, write, fold
from third import comparisons, selections

HERE=Path(__file__).resolve().parent
DATA=HERE/'list'
# Deltas from the BB00016 column, transcribed from the first five Ocean of
# Lights tables. No assumed basmala for any empty entry.
CHANGES={1:'اءله',4:'أحيي',48:'أبد',76:'أجزل',80:'أفرق',86:'أفرج',90:'أدلل'}
NOTEXT={*range(1,29),48,51,61,70,79}
DIFF1={38:'أشدد',46:'أطف',52:'أحقق'}
DIFF2={38:'أشدد',52:'أحقق'}
FIXED=(27,67) # day from which each forward step first applies
TERMINAL=84
SAMPLES={'all':(1,94),'first17':(1,17),'prompts':(18,19),
         'main':(20,76),'extension':(77,94),'variable':(1,84),
         'run1':(1,26),'run2':(27,66),'run3':(67,84),'tail':(85,94)}


def ocean(opening,folder=None):
    def seq(delta):
        return {i:fold(delta.get(i,t)) for i,t in opening.items()
                if i<=95}
    title=seq(CHANGES)
    first={i:fold(DIFF1.get(i,t)) for i,t in title.items() if i not in NOTEXT}
    second={i:fold(DIFF2.get(i,t)) for i,t in title.items() if i not in NOTEXT}
    if folder:
        for k in range(1,6):
            s=(folder/f'ool-gates-{k}.html').read_text()
            lines=re.findall(r'<tr[^>]*>(.*?)</tr>',s,re.S)[2:]
            assert len(lines)==19
            for day,l in enumerate(lines,1):
                j=(k-1)*19+day
                cell=re.findall(r'<t[dh](?: [^>]*)?>(.*?)</t[dh]>',l,re.S)[1]
                val=html.unescape(re.sub('<[^>]+>',' ',cell)).strip()
                assert title[j]==fold(val.split()[1]),(j,val[:55])
                if 'بسم' not in val:
                    assert j in NOTEXT
                    continue
                words=val.split('بسم',1)[1].split()
                assert fold(words[0])=='الله'
                for v,target in zip(words[1:3],(first,second),strict=True):
                    assert fold(v).removeprefix('ال')==target[j],(j,v)
    return dict(table=title,first_basmala=first,second_basmala=second)


def evidence():
    pages={}
    for line in (DATA/'daily.txt').read_text().splitlines():
        f,*words=line.split()
        for j,v in enumerate(words,1):
            pages[int(f),j]=v
    other=read(DATA/'daily-readers.csv')
    assert list(pages)==[(int(r['image']),int(r['row'])) for r in other]
    assert len(other)==94
    return other,{k:{i:fold(v) for i,v in enumerate(items,1)}
                  for k,items in [('lead',pages.values()),('A',[r['first'] for r in other]),
                                  ('B',[r['second'] for r in other])]}


def score(words,ref,start,stop,shift):
    return sum(bool(words[i]) and words[i]==ref.get(shift(i)) for i in range(start,stop+1))


def fitted(i,at=FIXED):
    return i+sum(i>=j for j in at)


def best(words,ref,n,stop=TERMINAL):
    # Permit a move before the very first position, a double move at the
    # same position, or no further effect (stop+1). Count all maximizers.
    prefix=[]
    for step in range(n+1):
        cur=[0]
        for i in range(1,stop+1):
            cur.append(cur[-1]+int(bool(words[i]) and ref.get(i+step)==words[i]))
        prefix.append(cur)
    hist=Counter()
    winners=[]
    mx=-1
    for at in combinations_with_replacement(range(1,stop+2),n):
        bounds=(1,)+at+(stop+1,)
        s=sum(prefix[j][y-1]-prefix[j][x-1] for j,(x,y) in enumerate(zip(bounds,bounds[1:])))
        hist[s]+=1
        if s>mx:mx,winners=s,[]
        if s==mx:winners.append(at)
    assert all(mx==score(words,ref,1,stop,lambda i:fitted(i,at)) for at in winners)
    return hist,winners


def evaluate(name,words,refs):
    for tag,ref in refs.items():
        for sample,(a,b) in SAMPLES.items():
            def calculate(fn):return score(words,ref,a,b,fn)
            # Use the original whole 361 as the reference in absolute reversal
            # for complete sets. The calendar, in addition, allows within-month reversal.
            row=dict(reader=name,target=tag,days=sample,n=b-a+1,
                     coverage=sum(i in ref for i in range(a,b+1)),
                     literal=calculate(lambda i:i),previous=calculate(lambda i:i-1),
                     following=calculate(lambda i:i+1),plus2=calculate(lambda i:i+2),
                     reverse_run=calculate(lambda i:a+b-i),
                     reverse_month=calculate(lambda i:19*((i-1)//19)+19-(i-1)%19),
                     reverse_whole=calculate(lambda i:362-i) if len(ref)>95 else '',
                     fitted=calculate(fitted),
                     coverage_fit=sum(fitted(i) in ref for i in range(a,b+1)))
            shifts=[calculate(lambda i:i+19*j) for j in range(-18,19) if j]
            row['other_month_best']=max(shifts)
            yield row


def main(raw,out,folder=None):
    refs=comparisons()
    other,judges=evidence()
    short={i:list(map(fold,v[2:])) for i,v in raw_text(raw,'BB00352').items()}
    for tag,mode in [('short','literal_slots'),('short_edited','edited_sensitivity')]:
        refs[tag]={i:s for i,j,s in selections(short,mode)}
    refs.update(ocean(refs['opening'],folder))
    rows=[]
    scores=[]
    opts=[]
    hists=[]
    for who,words in judges.items():
        print(who,'names',Counter(bool(t) for t in words.values()))
        scores.extend(evaluate(who,words,refs))
        for tag in ('opening','table','first_basmala','second_basmala'):
            for n in (0,1,2):
                hist,ties=best(words,refs[tag],n)
                hists.extend(dict(reader=who,target=tag,steps=n,hits=i,count=m) for i,m in sorted(hist.items()))
                opts.append(dict(reader=who,target=tag,steps=n,configurations=sum(hist.values()),
                    best=max(hist),n_ties=len(ties),ties=' '.join('+'.join(map(str,t)) for t in ties)))
        for i,t in words.items():
            k=fitted(i)
            rows.append(dict(reader=who,day=i,month=(i-1)//19+1,index=(i-1)%19+1,
                scan=other[i-1]['image'],row=other[i-1]['row'],reading=t or '-',
                summary=k,unit=(k-1)//19+1,gate=(k-1)%19+1,
                original=int(t==refs['opening'][i]),
                **{tag:int(t==ref[k]) if k in ref else '' for tag,ref in refs.items()}))
    for z in scores:
        if z['days'] in ('main','variable') and z['target'] in ('closing_2','opening','table','first_basmala'):
            print(*(z[x] for x in ('reader','days','target','n','literal','following','plus2','fitted','coverage_fit')))
    out.mkdir(exist_ok=True,parents=True)
    for f,data in [('daily-match',rows),('daily-scores',scores),('daily-best',opts),('daily-distribution',hists)]:
        write(out/(f+'.csv'),' '.join(data[0]),data)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
