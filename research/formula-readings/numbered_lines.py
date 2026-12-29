"""Nominal lines, talismans and direct numbered relations in original-language works.
python3 -B numbered_lines.py RAW PREP OLDER OUT QURAN
The output is a screen for manual interpretation.
"""
from measure import R,write,sys,Path,fold,Counter
from short_promise import all_books
from collections import defaultdict


ORD=['اول الاولي يكم اولين يکمين نخست نخستين','ثاني ثانيه الثانيه دوم دومين ثان ثانيين اثني اثنين',
     'ثالث ثالثه سوم سومين','رابع رابعه چهارم چهارمين','خامس خامسه پنجم پنجمين',
     'سادس سادسه ششم ششمين','سابع سابعه هفتم هفتمين','ثامن ثامنه هشتم هشتمين',
     'تاسع تاسعه نهم نهمين','عاشر عاشره دهم دهمين',
     'حادي حاديه يازدهم','ثاني ثانيه دوازدهم','ثالث ثالثه سيزدهم',
     'رابع رابعه چهاردهم','خامس خامسه پانزدهم','سادس سادسه شانزدهم',
     'سابع سابعه هفدهم','ثامن ثامنه هجدهم','تاسع تاسعه نوزدهم']
LEX={'L':'سطر سطور اسطر سطرين سطران سطري سطرا سطورا سطرها سطرهاي',
     'T':'طلسم طلسمان طلسمين طلاسم طلسمات طلسميات طلسميا طلسمي طلسميه طلسمها طلسمهاي',
     'S':'مربع مربعا مربعه مربعات مربعين چارگوش چهارگوش',
     'V':'ستر ستور استار سترين ستران سترا',
     'U':'فوق اعلي بالاي بالا','D':'تحت اسفل زير پايين',
     'F':'نار نارا نارين نيران اتش','W':'ماء مياه اب','G':'نور نورا انوار',
     'R':'ذكر ذكرا الذكر','P':'قلم اقلام'}
WORDS=defaultdict(set)


def normal(x):return fold(x).replace('ة','ه')


for k,terms in [*LEX.items(),*((i,s) for i,s in enumerate(ORD,1))]:
    for x in terms.split():
        for y in ('','و','ف'):
            for z in ('','ب','ل','ك','ال','بال','كال','لل'):
                WORDS[y+z+normal(x)].add(k)


def label(w,i):
    ks=WORDS.get(w[i],set())
    if not ks:return [],[]
    tags=sorted(k for k in ks if type(k) is str)
    numbers=sorted(k for k in ks if type(k) is int)
    if len(numbers)>1:
        assert numbers[-1]==numbers[0]+10
        j=int(i+1<len(w) and w[i+1] in ('عشر','عشره'))
        numbers=[numbers[j]]
    return tags,numbers


def hits(text):
    w=[v.replace('ة','ه') for v in text]
    occ=defaultdict(list)
    nums=[]
    for i,x in enumerate(w):
        if x not in WORDS:continue
        tags,numbers=label(w,i)
        for z in tags:occ[z].append(i)
        for n in numbers:nums.append((i,n))
    return occ,nums


def main(raw,prep,older,out,q):
    tally=defaultdict(Counter)
    rows=[];rels=[];sq=[];nom=[]
    for base,w,ref in all_books(raw,prep,older,q):
        a,h,f=(base[k]for k in ('author','work','family'))
        tag=dict(author=a,work=h,family=f)
        t=tally[a]
        t['works']+=1
        d,num=hits(w)
        choices=[]
        for key in ('L','T','V'):
            for i in d[key]:
                t[key]+=1
                at=dict(**tag,item=key,word=i+1,at=ref(i),noun=w[i])
                close={z:[j-i for j in d[z] if abs(j-i)<=20 and j!=i] for z in 'FWRGPT'}
                bits={z:' '.join(map(str,ls)) for z,ls in close.items()}
                for j in d['S']:
                    if abs(j-i)<=4:
                        sq.append(dict(**at,square=w[j],offset=j-i,**bits))
                        t[key+'sq']+=1
                if key!='V':
                    nom.append(dict(**at,**bits))
                for j,n in num:
                    if abs(i-j)>4 or i==j:continue
                    direct=abs(j-i)==1
                    choices.append((i,j,key,n))
                    rows.append(dict(**at,rank=n,ordinal=w[j],offset=j-i,
                        direct=int(direct),**bits))
                    t[key+'near']+=1
                    t[key+'next']+=int(direct)
        # No pairing of the same ordinal or of two readings of one line.
        for i,j,x,n in choices:
            for u,v,y,m in choices:
                if i>=u or max(i,j)>=min(u,v) or u-i>22:continue
                if x=='V' or y=='V':continue
                for z in ('U','D'):
                    for p in d[z]:
                        if max(i,j)<p<min(u,v):
                            rels.append(dict(**tag,first=ref(i),last=ref(u),
                                left=x,right=y,n=n,m=m,direction=z,marker=w[p],
                                direct=int(abs(i-j)==1 and abs(u-v)==1),
                                words=' '.join(str(a+1)for a in (i,j,p,u,v))))
                            t['links']+=1
    for key,table in [('nouns',nom),('numbers',rows),('links',rels),('square',sq)]:
        write(out/('lines-'+key+'.csv'),table)
    fields=['works','links']+[k+s for k in 'LTV' for s in ('','next','near','sq')]
    write(out/'lines-summary.csv',[dict(author=a,**{k:c[k] for k in fields}) for a,c in sorted(tally.items())])
    print(len(nom),len(rows),len(rels),len(sq))


if __name__=='__main__':
    d,n=hits('علي السطر الاول فوق سطر الثالث من طلسم الرابع الذي كان علي ثاني اثني السطور'.split())
    assert d['L']==[1,4,14] and d['T']==[7] and d['U']==[3] and [x[1] for x in n]==[1,3,4,2,2]
    assert hits('الحادي عشر'.split())[1]==[(0,11)]
    assert hits('السطر التاسع عشر'.split())[1]==[(1,19)]
    assert not hits('الكتاب المسطور'.split())[0]
    main(*map(Path,sys.argv[1:]))
