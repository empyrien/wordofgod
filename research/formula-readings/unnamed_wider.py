"""Usage: python3 -B unnamed_wider.py FORMS OUTPUT [--context].
Reads original-form paragraphs, no counts assumed. Outputs coordinates/categories only.
"""
import sys,csv,re,unicodedata as ud
from itertools import groupby
from bisect import bisect_right
from pathlib import Path
from hashlib import sha256
from collections import Counter
fixed=['من غیر اسم','بدون اسم','بی اسم','من غیر نام','بدون نام']
synonyms=['بغیر اسم','بغیر نام','غیر اسم','غیر نام','بی نام','بلا اسم','بلا نام','لا اسم','لا نام','بی اسامی','بدون اسامی','من غیر اسامی','بلا اسامی','غیر مسمی','بی مسمی','بدون مسمی','من غیر ذکر اسم','بدون ذکر اسم','بی ذکر اسم','بغیر ذکر اسم','من غیر ذکر نام','بدون ذکر نام','بغیر ذکر نام','عدم ذکر اسم','اسم نوشته نشد','اسماء نوشته نشد','اسم ذکر نشد','اسماء ذکر نشد','اسم مرقوم نشد','اسماء مرقوم نشد','اسم نداشت','اسامی نداشت','اسم ننوشته','اسماء ننوشته','من دون اسم','من دون نام','من دون ذکر اسم','من دون اسامی','بدون تسمیه','بلا تسمیه','من غیر تسمیه','من دون تسمیه','نا نوشته','نام ننوشته','نام نوشته نشد','نام مرقوم نشد','نام ذکر نشد','اسامی ننوشته','اسامی نوشته نشد','اسامی ذکر نشد','اسامی مرقوم نشد','اسمش نوشته نشد','اسم آن نوشته نشد','اسم ایشان نوشته نشد','اسماء ایشان نوشته نشد','اسماء مذکور نشد','اسم مذکور نشد','اسماء ذکر نشده','اسم ذکر نشده','اسم نوشته نشده','اسامی نوشته نشده','نام نوشته نشده','بی تعیین اسم','عدم تعیین اسم','عدم کتابت اسم','اسم معلوم نه','اسم معلوم نیست','نامعلوم الاسم','مجهول الاسم','نام معلوم نه','اسم معین نه','اسم تعیین نشد','اسم تعیین نشده','اسم معین نشده','اسم معین نشد','اسم نباشد','اسم نبوده','اسم نگذار','اسم نگذارند','اسم نگذارید','اسم ننویس','اسم ننویسند','اسم ننویسید','اسامی ننویسند','اسامی ننویسید','نام ننویسند','بدون عنوان','بی عنوان','من غیر عنوان','من دون عنوان','مجهول العنوان','بدون رؤوس','بلا اسماء','من دون اسماء','بی اسماء','من غیر اسماء','بدون ذکر اسامی','ذکر اسامی جایز نه','ذکر اسم جایز نه']
TRANSLATE=str.maketrans('کیىۀہەؤئأإآٱ','كييهههوياااا')
def letters(s):return re.sub(r'[^ء-غف-يپچژگ]','',ud.normalize('NFKD',s).translate(TRANSLATE))
# secondary independent action construction: actual wording for entering names on tablet
patterns=[('drawing lots',r'قرعه(?:را|به|قسمت|زن|انداخت|انداز|كشي|كش|بر)',),
          ('omission near name and writing',r'(?:اسماء|اسامي|اسم|نام)(?:[ء-غف-يپچژگ]{0,45})(?:نوشتهنشد|مرقومنشد|ذكرنشد|مذكورنشد|ثبتنشد|معيننشد|نوشتنجايزنه|ذكراسمجايزنه)'),
          ('write person name',r'(?:اسم|نام)(?:ش|او|هرنفس|هرکس|نفس|انشخص|ایشان|انها|اننفوس|هریک|انان|هركه|هرکه)?را(?:بر)?(?:نويس|بنويس|مرقوم|ثبت|رقم|كتابت|تحرير|درج)\w{0,15}'),
          ('names on head',r'(?:اسماء|اسامي|اسم|نام)(?:اوليا|عباد|نفوس|ايشان|انها|هريك)?(?:را)?(?:بر|در)(?:روس|رووس|راوس|راس|صدر|سر|رو|ظهر)(?:ال)?(?:لوح|الواح)'),
          ('distribute by choice',r'(?:بهر|هر)(?:نفسي|نفس|كسي|كس|كه|شخصي|شخص)(?:را)?(?:که|كه)?(?:مصلحت|اراده|صلاح|خوش|ميل|بخواه|خواه|بپسند|پسند)\w{0,30}')]
near=re.compile('الواح|لوح|توقيع|ورقه|مكاتيب|مكتوب|رقيم|صحيفه|صحايف')
def main():
 p,out,*opt=sys.argv[1:]
 categories=[('fixed',s,letters(s)) for s in fixed]+[('synonym',s,letters(s)) for s in synonyms]
 results=[]
 for pin,g in groupby((l.strip().split('\t') for l in open(p) if l.strip()),key=lambda r:r[0]):
  rows=list(g); text=''.join(letters(' '.join(r[2:])) for r in rows); ends=[];offset=0
  for r in rows:offset+=len(letters(' '.join(r[2:])));ends.append(offset)
  fixed_spans=[]
  all_hits=[]
  for group,form,pattern in categories:
   for m in re.finditer('(?='+pattern+')',text):
    a,b=m.start(),m.start()+len(pattern)
    if group=='fixed':fixed_spans.append((a,b))
    elif any(x<=a and b<=y for x,y in fixed_spans):continue
    all_hits.append((group,form,a,b))
  for form,pattern in patterns:
   for m in re.finditer(pattern,text):all_hits.append(('action',form,*m.span()))
  for group,form,a,b in all_hits:
   i,j=bisect_right(ends,a),bisect_right(ends,b-1)
   context=text[max(0,a-165):b+165]; qualified=bool(near.search(context))
   if group!='fixed' and not qualified:continue
   r=dict(pin=pin,first=rows[i][1],last=rows[j][1],category=group,form=form,start=a,end=b,writing_near=int(qualified),
          fixed_near=int(any(x < b+165 and y > a-165 for x,y in fixed_spans)))
   results.append(r)
   if '--context' in opt and (qualified or group=='fixed'):
    print(pin, r['first'],group,form,a, r['fixed_near'],context)
 with open(out,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(results[0]),lineterminator="\n");w.writeheader();w.writerows(results)
 print(Counter((r['category'],r['writing_near']) for r in results))
if __name__=='__main__':main()
