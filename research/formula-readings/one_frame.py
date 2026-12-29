"""Locate a unit in a frame occupied elsewhere by an actual number.
python3 -B one_frame.py RAW OUT PRIVATE
"""
from pathlib import Path
import sys, re, csv
from collections import Counter,defaultdict
from cells import form,write
from unspaced import read,digest

PRE=('','و','ف')
AR={11:'احد احدى',12:'اثنا اثني اثنتا اثنتي',13:'ثلاث ثلاثة ثلاثه',14:'اربع اربعة اربعه',
    15:'خمس خمسة خمسه',16:'ست ستة سته',17:'سبع سبعة سبعه',18:'ثمان ثماني ثمانية ثمانيه',
    19:'تسع تسعة تسعه'}
FA='يازده دوازده سيزده چهارده پانزده شانزده هفده هجده نوزده'.split()
DIMS=re.compile(r'[وفبلك]*(?:ال)?واحدا?$')
UNITS={}
for c in PRE:
    for q in ('واحد','واحدا','الواحد'):UNITS[(c+q,)]=(c,1)
    for v in range(11,20):
        for q in (FA[v-11],str(v)):UNITS[(c+q,)]=(c,v)
        for q in AR[v].split():
            for after in ['عشر','عشرا','عشرة','عشره']:UNITS[c+q,after]=c,v
START={q[0] for q in UNITS}


def windows(words):
    for i,w in enumerate(words):
        if w not in START:continue
        for n in (1,2):
            key=words[i:i+n]
            if len(key)==n and key in UNITS:
                c,v=UNITS[key]
                yield i,i+n,c,v


def instruction(w):
    target=('كل','بيت','الله','اكبر')
    for i,t in enumerate(w):
        if t=='كل' and w[i:i+4]==target:
            yield 'each',i,i+4
            if w[i+4:i+7]==('ليملين','عدد','اوراق'):yield 'long',i,i+7
        if i+2<len(w) and w[i+1] in ('في','در'):
            if DIMS.fullmatch(t) and DIMS.fullmatch(w[i+2]):yield 'unit',i,i+3
            if t in ('يك','ويك','فيك') and w[i+1:i+3]==('در','يك'):yield 'one',i,i+3
    count={i:j for i,j,c,v in windows(w) if v==19}
    for i,j in count.items():
        if j<len(w) and w[j] in ('بيت','بيتا','خانه'):j+=1
        if j+1 in count and w[j] in ('في','در'):yield 'nineteen',i,count[j+1]


def frames(items,w,dest):
    for i,j,c,v in windows(w):
        for n in (3,2):
            if i>=n and j+n<=len(w):
                k=(w[i-n:i],c,w[j:j+n])
                dest[n][k].append((*items,i,j,v))


def run(raw,out,private):
    assert form('ليملئن')=='ليملين'
    assert [v for i,j,c,v in windows(tuple(map(form,'وفی الواحد احد عشر واثنتی عشرة و واحدا في واحد ۱۹ نوزده'.split()))) ]==[1,11,12,1,1,19,19]
    metadata={m['pin']:m for m in read(raw/'records.csv') if m['panel'] in ('BH','BB','AB')}
    choose={}
    for h,r in metadata.items():
        k=r['panel'],r['family']
        y=-int(r['words']),h
        choose[k]=min(y,choose.get(k,y))
    main={v[1] for v in choose.values()}
    db={n:defaultdict(list) for n in [3,2]};positions=[];coord={}
    with (private/'one-context.txt').open('w') as g,(raw/'forms.tsv').open() as f:
        for row in f:
            if row[:7] not in metadata:continue
            h,p,*ws=row.rstrip('\n').split('\t')
            pairs=[(i,z) for i,t in enumerate(ws,1) if (z:=form(t))]
            if not pairs:continue
            at,w=zip(*pairs)
            for tag,i,j in instruction(w):
                positions.append(dict(pin=h,paragraph=p,first=at[i],last=at[j-1],tag=tag))
                print(h,p,at[i],tag,' '.join(w[max(0,i-15):i]),'|',' '.join(w[i:j]),'|',' '.join(w[j:j+15]),file=g)
            if h in main and any(t in START for t in w):
                coord[h,p]=at
                frames((h,p),w,db)
    write(out/'one-objects.csv',positions)
    print(Counter((q['pin'][:2],q['tag']) for q in positions))
    found=[];allcounts=[]
    with (private/'one-shared.txt').open('w') as g:
        for n in (3,2):
            used=set();lm=defaultdict(set);rm=defaultdict(set);ids=defaultdict(set)
            for k,places in db[n].items():
                a=[z for z in places if z[-1]==1]
                b=[z for z in places if z[-1]!=1]
                if not a or not b:continue
                kh=digest('/'.join([' '.join(k[0]),k[1],' '.join(k[2])]))
                for h,p,i,j,_ in a:
                    for h2,p2,i2,j2,v in b:
                        if metadata[h]['family']==metadata[h2]['family']:continue
                        stats=(h[:2],h2[:2],v)
                        ids[stats].add(kh)
                        lm[stats].add((h,p,i))
                        rm[stats].add((h2,p2,i2))
                        found.append(dict(width=n,frame=kh,unit=h,p=p,i=coord[h,p][i],end=coord[h,p][j-1],
                            other=h2,q=p2,j=coord[h2,p2][i2],stop=coord[h2,p2][j2-1],value=v))
                        if (stats,kh) not in used:
                            print(n,stats,h,p,i+1,h2,p2,i2+1,' '.join(k[0]),k[1]+'…',' '.join(k[2]),file=g)
                        used.add((stats,kh))
            for aa in ('BB','BH','AB'):
                for bb in ('BB','BH','AB'):
                    for v in range(11,20):
                        stats=aa,bb,v
                        allcounts.append(dict(width=n,unit=aa,number=bb,value=v,frames=len(ids[stats]),
                            unit_sites=len(lm[stats]),number_sites=len(rm[stats])))
            targets={f for (x,y,v),z in ids.items() if v==19 and 'BH' in (x,y) for f in z}
            print('width',n,'joined patterns',len(used),'distinct BH at 19',len(targets))
            if n==3 and len(targets)>=5:break
    write(out/'one-summary.csv',allcounts)
    if found:write(out/'one-shared.csv',found)
    else:(out/'one-shared.csv').write_text('width,frame,unit,p,i,end,other,q,j,stop,value\n')


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
