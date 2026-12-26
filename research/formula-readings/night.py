"""Compare explicit positions, letter names and the attributes of the two prayers.
python3 -B night.py RAW OUTPUT
"""
from marks import NAMES,HOLY,read,sys,Path,fold,Counter,write,json
from collections import defaultdict
import re
CALENDAR='بهاء جلال جمال عظمة نور رحمة كلمات كمال اسماء عزة مشية علم قدرة قول مسائل شرف سلطان ملك علاء'.split()
PRED=CALENDAR[:14]+'من سلطان ملك علاء ايات'.split()
LIGHT='عظمة نور رحمة'.split()
COMP='BB00192 BB00256 BB00169 BB00190 BB00109 BB00201 BB00163 BB00391'.split()
TARGET=set(COMP)|{'BB00057','BB00678','BB00258'}
# For a secondary comparison only. Three short final alifs,
# a nominal plural and an abstract derivative. No letter is changed.
RELATED={'بها':'بهاء','اسما':'اسماء','علا':'علاء','كمالات':'كمال','سلطنة':'سلطان'}


def source(raw):
    base=defaultdict(dict)
    for line in (raw/'forms.tsv').open():
        if line[:7] in TARGET:
            h,p,*v=line.split()
            base[h][int(p)]=v
    return base


def refr(w):
    return int(bool(re.search(r'(?:^| )و?من يستظل في ظله(?: |$)',' '.join(w))))


def dawn(w):
    # Each paragraph apart from the short light petition still carries one
    # letter name. This reads the name near the petition, without filling it in.
    i=w.index('حرف')
    k=max(q for q,x in enumerate(w[:i]) if x=='كل')
    assert w[k-1]=='تنزلن'
    return dict(noun=w[k+1],word=w[i+1],letter=NAMES[w[i+1]],after=refr(w[i+2:i+14]),
                before=refr(w[max(0,i-12):i]))


def night(row,n):
    w=list(map(fold,row))
    i=w.index('حرف')
    # The attribute is governed by bi- in this particular prayer.
    candidates=[j for j,q in enumerate(w)if q.startswith('ب') and 2<len(q) and q!='بما' and abs(j-i-1)<=20]
    j=candidates[0]
    same=[k for k in candidates if w[k]==w[j]]
    d=min(abs(k-i-1) for k in same)
    assert len(same)==(1 if n==1 else 2)
    word=w[j][1:]
    if word=='من':assert 'نّ' in row[j]
    rival=[abs(k-i-1) for k in candidates if w[k][1:] in LIGHT and k not in same]
    return dict(raw=w[j],noun=word,letter=NAMES[w[i+1]],word=w[i+1],distance=d,
                closest=int(not rival or min(rival)>d),before=refr(w[max(0,i-12):i]),
                after=refr(w[i+2:i+14]),first=j+1,last=same[-1]+1,mark=i+2)


def controls(base):
    # Reconstruct BB00057 using its own text and keep page readings separate.
    t=[fold(x) for q in range(4,11)for x in base['BB00057'][q]]
    vs=[t[i+1][2:] for i,x in enumerate(t) if x=='انما']
    assert 'جواهر العلم' in ' '.join(t)
    vs.insert(10,'علم')
    assert len(vs)==18
    z=list(map(fold,base['BB00678'][3]))
    lit=[z[j-1][2:] for j,w in enumerate(z)if w=='عليك']
    assert len(lit)==19
    u=list(map(fold,base['BB00258'][5]))
    long=[u[i+1]for i,x in enumerate(u[:-1]) if x=='كل'and u[i-1]in ('من','ومن')]
    assert len(long)>=22
    return vs,lit,long


def main(raw,out):
    b=source(raw)
    vs,lit,long=controls(b)
    a=b['BB00256']
    d=b['BB00201']
    assert all(''.join(map(fold,v[1]))==HOLY for v in (a,d))
    assert 'نورك' in list(map(fold,d[5])) and list(map(fold,d[5])).count('حرف')==1
    assert len(PRED)==len(HOLY)==19
    lookup={x['noun']:x for x in (dawn(list(map(fold,d[p])))for p in range(2,20))}
    order=list(lookup)
    assert len(order)==18
    order.insert(4,'نورك')
    table=[]
    for n,expected in enumerate(PRED,1):
        q=night(a[n+1],n)
        token=order[n-1]
        pot=lookup.get(token,{})
        ns=q['noun']; letter=pot.get('letter','')
        r=dict(index=n,opening=HOLY[n-1],forecast=expected,night_word=q['raw'],night_letter=q['letter'],
           literal=int(ns==expected),related=int(RELATED.get(ns,ns)==expected),
           near=q['distance'],closest=q['closest'],night_pre=q['before'],night_post=q['after'],
           dawn_noun=token,dawn_letter=letter,dawn_para=n+1-int(n>=5),
           dawn_pre=pot.get('before',''),dawn_post=pot.get('after',''),
           dawn_matches=int(letter==HOLY[n-1]),month=CALENDAR[n-1],longer=long[n-1],
           visitation=vs[n-1] if n<=18 else '',litany=lit[n-1],
           first=q['first'],last=q['last'],letter_position=q['mark'])
        table.append(r)
    write(out/'night.csv',table)
    sig={k:sum(int(r[k] or 0) for r in table) for k in ('literal','related','night_pre',
               'night_post','dawn_pre','dawn_post','dawn_matches')}
    sig.update(night_letters=sum(r['night_letter']==r['opening']for r in table),
          three=sum(r['literal']*r['closest'] for r in table[3:6]),
          shared_possessive=sum(r['dawn_noun']==r['longer']for r in table))
    print(sig)
    print([(r['index'],r['forecast'],r['night_word'],r['dawn_noun'],r['dawn_letter'])
                   for r in table if not r['literal'] or not r['dawn_matches']])
    print('other',vs,lit)
    rows=[]
    for h in COMP:
        ps=[(p,list(map(fold,w))) for p,w in b[h].items()]
        all_words=[x for p,w in ps for x in w]
        inv,marks=read(ps)
        rows.append(dict(work=h,paragraphs=len(ps),count=len(all_words),
             at_start=next((x[2]for x in inv if x[0]==1),''),
             marks=len(marks),letters=''.join(a[-1] for a in marks),shadow=sum(refr(w)for p,w in ps)))
    write(out/'companions.csv',rows)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
