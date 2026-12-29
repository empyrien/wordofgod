"""Two Persian notes and one spelling test. Positions count from one.
python3 -B calendar_days.py RAW PREP OUTPUT [PRIVATE_NOTES]
"""
from pathlib import Path
from collections import Counter
from datetime import date, timedelta
import re,sys
from springs import corpora,write

NAME='BB00003'
SCOPE={'BB00003','BB00016','BB00352'}
WD=('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday')
# Proleptic sunset test, not a 19th-century tabulation. IMCCE tables for
# spring, 20 and 21 March, 1844-68. Classify at 14:45 UTC for Tehran, and
# retain both dates on the only close case (1861, 14:46). See dates.md.
MARCH20={1844,1848,1852,1856,1860,1865,1868}
DAY_OFFSET=(12-1)*19+12-1
def dates():
    rows=[]
    for epoch in (1844,1850):
        for n in range(1,20):
            y=epoch+n-1
            base=20 if y in MARCH20 else 21
            starts={'March_21':date(y,3,21),'equinox_Tehran_approx':date(y,3,base),
                    '361_days':date(epoch,3,21 if epoch==1844 else 20)+timedelta(days=(n-1)*361)}
            for method,start in starts.items():
                for delta in (-1,0,1):
                    event=start+timedelta(days=delta+DAY_OFFSET)
                    rows.append(dict(epoch=epoch,year=n,method=method,
                                     marginal=int(y==1861 and method.startswith('equinox')),
                                     shift=delta,start=str(start+timedelta(days=delta)),
                                     civil_day=str(event),weekday=WD[event.weekday()],
                                     friday=int(event.weekday()==4)))
    assert len(rows)==342
    assert {r['civil_day'] for r in rows if r['epoch']==1844 and r['year']==6 and
            r['shift']==0 and r['method']!='361_days'}=={'1849-10-27'}
    return rows


DAYS='جلال جمال كمال فضال فضاء عدال استجلال استقلال سبت احد اثنين ثلثاء ثلاثاء اربعاء خميس جمعة جمعه شنبه يكشنبه دوشنبه سهشنبه چهارشنبه پنجشنبه ادينه'.split()
DAY=re.compile('[وفبلك]?(?:ال)?(?:يوم|روز|ليلة|ليله|شب)(?:ي)?')
MON=re.compile('[وفبلك]?(?:ال)?(?:شهر|ماه)')
YEAR=re.compile('[وفبلك]?(?:ال)?(?:سنة|سنه|عام|سال)')
WEEK=re.compile('[وفبلك]?(?:ال)?(?:'+ '|'.join(DAYS)+')')
RISESET=re.compile('[وفبلك]?(?:ال)?(ظهور|غروب|طلوع|افول)(?:ي|ه|نا|كم|ش|ست|است|ات)?')
DAY_EVENT=re.compile('([وفبلك]?(?:ال)?(?:يوم|روز)(?:ي)?)(?:(?:ال)?(ظهور|غروب|طلوع|افول)(?:ي|ه|نا|كم|ش|ست|است|ات)?)?')
RELATIVE=re.compile('ظه[رو]|غرب|طل[عو]|غروب|اف[ول]ل')
SUN=re.compile('شمس|افتاب|خورشيد')
def role(p):
    if 1576<=p<=1657:return 'prayer'
    for start,end,label in [(1238,1267,'IV.8'),(2705,2739,'VI.16'),(2740,2769,'VI.17')]:
        if start<=p<=end:return label
    return ''


def events(w):
    for i,t in enumerate(w):
        if 'يوم' not in t and 'روز' not in t:continue
        m=DAY_EVENT.fullmatch(t)
        if not m:continue
        if m[2]:yield i,m[2],0
        elif i+1<len(w) and (k:=RISESET.fullmatch(w[i+1])):
            yield i,k[1],1


def date_terms(w):
    # Read in order within a 42-word window. Do not require the date or
    # a month to be spelled as predicted. Allow a single attached prefix.
    ident=lambda pat,t:bool(pat.fullmatch(t))
    for i,t in enumerate(w):
        if 'يوم' not in t and 'روز' not in t and 'ليل' not in t and 'شب' not in t:continue
        if not ident(DAY,t):continue
        stop=min(len(w),i+42)
        dayname=next((j for j in range(i+1,min(stop,i+4)) if ident(WEEK,w[j])),None)
        if not dayname:continue
        days=[j for j in range(dayname+1,stop) if ident(DAY,w[j])]
        months=[j for j in range(dayname+1,stop) if ident(MON,w[j])]
        years=[j for j in range(dayname+1,stop) if ident(YEAR,w[j])]
        if months and years and months[0]<years[-1]:
            yield i,dayname,days,months,years


def main(raw,prep,out,private=None):
    assert list(events('و يوم الظهور روز غروب یومغروب این یوم غروبات'.replace('ی','ي').split()))==[(1,'ظهور',1),(3,'غروب',1),(5,'غروب',0),(7,'غروب',1)]
    assert list(date_terms('يوم الاستقلال من يوم العلم من شهر العلم من سنة الجاب'.split()))
    assert not list(date_terms('يوم الاستقلال من يوم العلم من شهر العلم'.split()))
    rows=[]
    tally=Counter()
    notes=private.open('w') if private else None
    yrs=[]
    markers=[]
    for src,h,w,pos in corpora(raw,prep):
        tally[src]+=1
        for i,k,d in events(w):
            p,j=pos[i] if pos else (0,0)
            context=role(p) if h==NAME else ''
            rows.append(dict(source=src,id=h,paragraph=p or '',word=j or '',position=i+1,
                             type=k,adjacent=d,target=context))
            if notes: print('day',h,p,j,i+1,k,' '.join(w[max(0,i-10):i+15]),file=notes)
        for i,j,days,months,years in date_terms(w):
            p,t=pos[i] if pos else (0,0)
            civil=any(day<month<year for day in days for month in months for year in years)
            yrs.append(dict(source=src,id=h,paragraph=p or '',word=t or '',position=i+1,
                            name=j+1,second_day=int(civil),month=months[0]+1,year=years[-1]+1))
            if notes:print('date',h,p,t,i+1,int(civil),' '.join(w[max(0,i-6):years[-1]+6]),file=notes)
        if h==NAME:
            for i,(p,t) in enumerate(pos):
                if not role(p):continue
                v=w[i]
                if any(m.search(v) for m in (RELATIVE,SUN)) or DAY.fullmatch(v):
                    markers.append(dict(section=role(p),paragraph=p,word=t,position=i+1,
                                        root=int(bool(RELATIVE.search(v))),sun=int(bool(SUN.search(v))),
                                        day=int(bool(DAY.fullmatch(v)))))
                    if notes:print('gate',p,t,' '.join(w[max(0,i-4):i+5]),file=notes)
    if notes:notes.close()
    out.mkdir(exist_ok=True,parents=True)
    for name,seq in [('calendar_days',dates()),('events',rows),('dating',yrs),('day-markers',markers)]:
        print(name,len(seq))
        write(out/(name+'.csv'),' '.join(seq[0]),seq)
    print(tally,'date frames',Counter((r['source'],r['id'][:2],r['second_day']) for r in yrs if r['source']=='inventory'))
    print('three texts',Counter((r['id'],r['type']) for r in rows if r['id'] in SCOPE))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
