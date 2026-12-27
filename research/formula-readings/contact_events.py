#!/usr/bin/env python3
"""Independent phrase-window check over all registered contact paragraphs."""
import argparse
import csv
import re
import unicodedata
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('--contacts',type=Path,required=True)
p.add_argument('--forms',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--private',action='store_true')
a=p.parse_args()


def fold(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.translate(str.maketrans('يكۀةىؤأإآ','یکههیوااا'))) if unicodedata.category(c)[0]=='L' or c.isdigit())


terms={
 'completed': 'رساندیم رساندم رساندند رسانیدم رسانیدند رسانیدیم داده شد داده شدند دادم دادیم دادند دادید بدست رسید بدست آمد دریافت نمودند دریافت شد وصول یافت واصل گردید واصل گشت واصل شد رسیدند رسیدید رسیدیم رسیدم نائل شدند فائز شدند فائز گشتند زیارت نمودند زیارت کردند زیارت شد مطلع شدند تحویل شد تحویل داد تسلیم شد تسلیم نمود تسلیم گردید اخذ نمود اخذ شد اخذوا اخذتم اخذت قبضوا قبضتم وصلتم وصلت وصلوا وصلهم وصل الیهم بلغهم بلغتهم ابلغنا ابلغهم ابلغت اعطیت اعطینا اعطوا اعطیتم سلمت سلمنا اسلمت ارسلنا ارسلت بعثنا بعثت استلموا تسلموا ناولنا'.split(' '),
 'group': ['هر یک','هر نفسی','هر نفری','هر کدام','یک یک','واحدا بعد واحد','کل نفوس','کل اسامی','جمیع اسامی','اسامی کل','فهرست','اسامی مذکور','اسماء مذکور','همه','جمیع','نفوس مذکور','نفوس معلوم','نفوس معروف','نفسین','نفوس معینه','آن نفوس','آن اشخاص','اولئک','کل واحد','کل نفس','کلهم','اسمائهم','اسماء ال','الاسماء','کل من'],
 'document': ['لوح','الواح','صحیفه','صحف','رقعه','اوراق','ورقه','کتاب','مکتوب','نامه','دستخط','آثار','نوشتجات','آیات','رساله','رسائل','سجلات','مسطورات','محررات','مرقومه','مراسلات','آنچه نازل','ما نزل','ما انزل','خط تنزیل'],
 'distinct': ['غصن اکبر','غصنین','غصن اعظم','غصنین و خادم','بخط','خط خادم','بدستخط','من غیر اسم','بدون اسم','بلااسم','بی اسم','اسم نوشته','نام نوشته','اسامی تازه','عدم ذکر اسم','اسم هر یک','ذکر اسامی','رؤوس الواح','شهادت اشرف','شهید اشرف','مهدی خان','فتح آباد','آباده','ارض صاد','ارض شین','توجه بارض ش','تفصیل','فهرست','عدد','چهارده','تسعة','خمس','اسم اعظم','اسم جود','حیدر قبل علی'],
}
# Preserve compounds that were written with spaces above through a separate set.
terms['completed'] += ['داده شد','بدست رسید','بدست آمد','دریافت نمودند','دریافت شد','وصول یافت','واصل گردید','واصل گشت','واصل شد','نائل شدند','فائز شدند','فائز گشتند','زیارت نمودند','زیارت کردند','زیارت شد','مطلع شدند','تحویل شد','تحویل داد','تسلیم شد','تسلیم نمود','تسلیم گردید','اخذ نمود','اخذ شد','وصل الیهم']
# Simple verbs like شد and نمودند do not establish completion alone.
terms['completed'] = [x for x in terms['completed'] if x not in {'داده','شد','شدند','بدست','آمد','دریافت','نمودند','وصول','یافت','واصل','گردید','گشت','نائل','فائز','زیارت','کردند','مطلع','تحویل','داد','تسلیم','نمود','اخذ','الیهم','وصل'}]
rx={k:re.compile('|'.join(sorted({re.escape(fold(x)) for x in v},key=len,reverse=True))) for k,v in terms.items()}
contacts={r['work']:r for r in csv.DictReader(a.contacts.open())}
rows=[]
for line in a.forms.open():
    parts=line.rstrip('\n').split('\t')
    if len(parts)<3 or parts[0] not in contacts:continue
    work,paragraph,*words=parts
    for i in range(len(words)):
        if not rx['completed'].search(fold(''.join(words[i:i+3]))):continue
        # Loose broad context includes completed receipts whose object is implied.
        lo=max(0,i-12);hi=min(len(words),i+15);context=''.join(words[lo:hi]);marks=[k for k in ('group','document','distinct') if rx[k].search(fold(context))]
        if not marks:continue
        rows.append(dict(work=work,paragraph=paragraph,word=i+1,AH=contacts[work]['AH'],route=contacts[work]['route'],marks=';'.join(marks),window=f'{lo+1}-{hi}',text=' '.join(words[lo:hi])))
# Retain first overlapping hit per paragraph/window to avoid duplicate three-word detection.
seen={};unique=[]
for row in rows:
    k=(row['work'],row['paragraph']);i=row['word']
    if i-seen.get(k,-99)<=4:continue
    seen[k]=i;unique.append(row)
fields=['work','paragraph','word','AH','route','marks','window']
if a.private:fields.append('text')
with (a.out/('completed-private.tsv' if a.private else 'contact-events.tsv')).open('w') as f:
    w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(unique)
print('Completed action contexts:',len(unique))
