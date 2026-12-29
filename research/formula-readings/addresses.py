"""Coverage only. No words from the body are examined except for length.
python3 -B addresses.py RAW OUT
"""
from pathlib import Path
import csv,json,re,unicodedata as u
from itertools import groupby
from physician import save
import sys
raw,out=map(Path,sys.argv[1:])
table=json.loads((Path(__file__).resolve().parents[1]/'recipient-names/names.json').read_text())
names={**table['men'],**table['women']}
# exclude titles/epithets, names of God used alone, ordinal/comparatives and titles by rank,
# as well as names presented only as servants of God or a compound to avoid alternate spellings.
allow=set('محمد حسين احمد مهدي باقر جواد ابراهيم كاظم مصطفى اسمعيل حيدر محمود جعفر يوسف موسى عباس اشرف هاشم خليل قاسم سليمن هادي يحيي سلمان محسن حبيب جلال رسول مجيد نصير حميد مرتضي طاهر شفيع صالح جليل كمال منير داود اسكندر مراد منوچهر خداداد هدايت قنبر فاطمه خديجه سكينه زهرا مريم گوهر هاجر معصومه ربابه شيرين نرگس رقيه مرضيه شمسيه طاهره راضيه كلوثوم بلقيس شهربانو حميده حبيبه صفيه امينه شريفه خاور ثمره'.split())
# Some allowed personal names are divine attributes when used outside a personal address;
# they require both corpus address and correct catalogue recipient. Keep candidates unadjudicated for an upper bound.
def norm(s):return re.sub(r'[^ء-غف-يپچژگ]','',u.normalize('NFKD',s).translate(str.maketrans('کیىۀہەؤئأإآٱ','كييهههوياااا')))
allow={norm(x) for x in allow if len(norm(x))>=4}
allow.update(('اسماعيل','سليمان','كلثوم'))
names={k:norm(v) for k,v in names.items() if norm(v) in allow}
def cat_names(s):
 s=re.sub(r"['‘’`]",'',s.lower()).replace('-',' ')
 s=re.split(r'\bet al\b|\band\b',s)[0]
 ws=re.findall('[a-z]+',s)
 if any(w in ws for w in 'son daughter mother father wife brother sister uncle aunt cousin nephew niece grandson household relatives friend servant'.split()):return set()
 return {names[w] for w in ws if w in names}


forms={}
for pin,g in groupby((l.strip().split('\t') for l in (raw/'forms.tsv').open() if l.startswith('BH')),key=lambda r:r[0]):
 rows=list(g)
 if sum(len(r)-2 for r in rows)<650:continue
 opening=[];n=0
 for _,p,*w in rows:
  for j,z in enumerate(w):
   if n<150:opening.append((p,j+1,z,norm(z)))
   n+=1
 forms[pin]=(opening,n)
families={r['pin']:r['family'] for r in csv.DictReader((raw/'records.csv').open())}
catalog={r['PIN']:r for r in csv.DictReader((raw/'catalog.csv').open())}
prefix=set(map(norm,'جناب حضرت اقای آقای اقا آقا حاجی میرزا ملا مولا سید سیّد حبیب محبوب مکرم عبد'.split()))
markers=set(map(norm,['یا','ای']))
def hits(words, candidate):
 out=[]
 for i,w in enumerate(words):
  if w not in markers:continue
  for j in range(i+1,min(i+6,len(words))):
   if words[j] in candidate:
    out.append((i,j,words[j]))
    # first addressed personal name only, even when full name is compound
    break
   if words[j] not in prefix:break
 return out
results=[]
qualified=0
for pin,(op,n) in forms.items():
 c=catalog[pin];m=re.match(r'^(\d{4})-(\d{2})-(\d{2})(?:\s|$)',c['Date'])
 if not m:
  m=re.match(r'^(\d{4})(?:-(\d{2}))?(?:\s|$)',c['Date'])
 if not m and c['Date']:continue
 date_grade='undated' if m is None else 'day' if len(m.groups())==3 else 'month' if m[2] else 'year'
 vs=[a[3] for a in op];who=cat_names(c['Recipient'])
 if not who:continue
 qualified+=1
 address_cases=[('vocative',i,j,name) for i,j,name in hits(vs,who)]
 # Only addressed short opening headings with a conventional honorific and subsequent blessing.
 for j,z in enumerate(vs):
  if z not in who or j>35:continue
  if op[j][1]>6 or not any(x in vs[max(0,j-4):j] for x in prefix):continue
  if any(x in markers for x in vs[max(0,j-4):j]):continue
  if not any(x.startswith('عليه') or x.startswith('عليك') or x in ('بها','بهاء') for x in vs[j+1:j+7]):continue
  address_cases.append(('heading',max(0,j-3),j,z))

 for mode,i,j,name in address_cases:
  results.append(dict(work=pin,family=families[pin],name=name,year=int(m[1]) if m else 0,
                  precision=date_grade,mode=mode,paragraph=op[j][0],word=op[j][1],opening=j+1,words=n))
save(out/'addresses.csv',results)
summary=[]
for grade in ('dated','day','any'):
 for time in ('all','before1297','from1297'):
  s=[r for r in results if (grade=='any' or grade=='dated'and r['year'] or grade=='day'and r['precision']=='day')
                       and (time=='all' or time=='before1297'and 0<r['year']<1297
                           or time=='from1297'and r['year']>=1297)]
  summary.append(dict(precision=grade,period=time,candidates=qualified,sites=len(s),
                 works=len({r['work']for r in s}),families=len({r['family']for r in s}),names=len({r['name']for r in s})))
save(out/'addresses-counts.csv',summary)
