#!/usr/bin/env python3
"""Screen the registered contacts for correspondence even without distribution verbs.
Output only coordinates and feature labels unless --private is explicitly specified.
"""
import argparse
import csv
import re
import unicodedata
from collections import defaultdict, Counter
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--contacts', type=Path, required=True)
parser.add_argument('--forms', type=Path, required=True)
parser.add_argument('--out', type=Path, required=True)
parser.add_argument('--private', action='store_true')
args = parser.parse_args()


def normalize(text):
    text = unicodedata.normalize('NFKD', text)
    text = text.translate(str.maketrans('يكۀةىؤأإآ', 'یکههیو ااا'.replace(' ', '')))
    return ''.join(c for c in text if unicodedata.category(c)[0] == 'L' or c.isdigit())


# Match lexical stems within words to retain Persian clitics and Arabic inflection;
# adjacent-token matches cover compound spellings. Labels deliberately include
# receipt, petition, reading, concealment and destination rather than just giving.
patterns = {
    'document': 'الواح|لوح|صحیف|صحف|ورق|اوراق|رقع|رساله|رسال|مکتوب|مراسله|مراسلات|دستخط|نوشتجات|نامه|نامجات|کتاب|کتب|اثار|ایات|مسطورات|مرقومه|محرر',
    'delivery': 'ارسال|فرستاد|فرستاده|ارسلت|اُرسل|بعث|تسلیم|تحویل|اعطا|اعطی|عطا|انعام|تفویض|بخشید|داد|رسان|ابلاغ|توزیع|تقسیم|توزع|هدیه|اعطین|دفع|بذل|منح|وقدمت|تقدیم|ایصال|اداء|ادا|سپرد|حمل|ببر|بده|وهاب|وصول',
    'receipt': 'واصل|وصل|رسید|رسد|اخذ|اخذت|اخذنا|تلق|استلام|دریافت|قبض|اقتبال|فائز|نائل|زیارت|ملاحظه|مطالعه|قرائت|قرأ|تلاوت|اطلاع|استماع|سمع|اصغا|حاصل',
    'report': 'تفصیل|شرح|بیان|عرض|عریض|عرايض|مذکور|ذکر|اخبار|خبر|انباء|نبأ|اعلام|ابلاغ|مخابره|مرقوم|تحریر|نوشت|بلغ|عرف|حکایت|قصه|اطلاع|جواب|اجابه|نوشته|ثبت|بیّن|فسر|بفهم',
    'person': 'نفوس|نفسی|شخص|اشخاص|افراد|فرد|رجال|انفس|اولیا|احبا|احب|مومنین|مقبل|مخلص|هرکس|هرکه|هرکدام|هر یک|کلهم|جمعی|اسم|اسما|نام|معروف|معلوم',
    'unnamed': 'غیراسم|بلااسم|بلاسم|بیاسم|بینام|منغیراسم|منغیرذکر|عدمذکر|ذکرنش|اسمنداش|اسمندار|اسمنمی|اسمنب|رؤسالواح|روسالواح|هرلوح|هرورقه|هرصحیفه|کتم|ستر|خفی|مستور|مکنون|سرّ|راز|محو|حفظاسما',
    'quantity': 'عدد|اعداد|تعداد|قطعه|فقره|ورقه|لوحی|نهقطعه|نهو|پنج|چهارده|اربعهعشر|اربععشر|اربععشره|تسعه|تسع|خمس|اسم اعظم|اسمالاعظم|عددها|عددهاء|عددجود|عددجواد',
    'scribe': 'غصنین|اغصان|غصناکبر|غصناعظم|غصن|خادم|کاتب|خط|تحریر|کتابت|بخط|بدستخط',
    'jud': 'جواد|اسمجود|باسمجود|حضرتجود|جنابجود|قزوینی|قزوین',
    'haydar': 'حیدر|حیدرعلی|حیدرقبلعلی|علیقبلحیدر|علیقبلحا',
    'event': 'اشرف|آباده|اباده|مدینهعشاق|فتحاباد|فتحآباد|بوانات|بوانات|مروست|کرمان|شیراز|اصفهان|ارضصاد|ارضشین|خراسان|مهدیخان|رئیس|شهادت|شهید|شهدا|منع|ممنوع|حکمت|احتیاط|مصلحت|مخفی',
    'travel': 'توجه|توجّه|حرکت|مسافرت|مسافر|سفر|رجوع|مراجعت|ورود|اقامت|جهت|شطر|دیار|بلاد|اطراف|صاد|شین|عزیمت|تشرف|توقف',
}
compiled = {key: re.compile('|'.join(re.escape(normalize(part)) for part in raw.split('|'))) for key, raw in patterns.items()}

contacts = {row['work']: row for row in csv.DictReader(args.contacts.open())}
paragraphs = defaultdict(list)
with args.forms.open() as stream:
    for line in stream:
        fields = line.rstrip('\n').split('\t')
        if len(fields) < 2:
            continue
        work, paragraph, *words = fields
        if work not in contacts:
            continue
        words_normal = [normalize(word) for word in words]
        paragraphs[work].append((paragraph, words, words_normal))

args.out.mkdir(parents=True, exist_ok=True)
features_rows = []
for work, texts in paragraphs.items():
    contact = contacts[work]
    year = re.search(r'\d{4}', contact['AH'])
    recent = (not year or int(year.group()) >= 1305)
    for index, (paragraph, words, normal) in enumerate(texts):
        hits = defaultdict(set)
        for i, token in enumerate(normal):
            next_token = normal[i+1] if i+1 < len(normal) else ''
            for key, expression in compiled.items():
                if expression.search(token) or any(m.start() < len(token) < m.end() for m in expression.finditer(token+next_token)):
                    hits[key].add(i+1)
        if not hits:
            continue
        # Broad candidate classes. Distances are not exclusions — whole-paragraph
        # cooccurrences, isolated route/event markers, and neighboring paragraphs
        # stay on the output for manual review. Every paragraph is auditable.
        groups = set(hits)
        close = set()
        for key in ('delivery','receipt','report','person','unnamed','quantity','scribe','event','travel'):
            if any(abs(a-b) <= 30 for a in hits['document'] for b in hits[key]):
                close.add(key)
        tagged = sorted(key for key in groups if hits[key])
        broad = bool(hits['document']) and bool(groups & {'delivery','receipt','report','person','unnamed','quantity','scribe'})
        route_event = bool(groups & {'jud','haydar','event'})
        distinctive = bool(hits['unnamed'] or hits['quantity'] or (hits['scribe'] and hits['document']))
        score = 3*bool(hits['document']) + 2*bool(hits['delivery'] or hits['receipt']) + 2*bool(hits['report']) + 2*bool(hits['person']) + 3*distinctive + 2*bool(hits['jud'] or hits['haydar']) + 2*bool(hits['event']) + bool(recent) + len(close)
        features_rows.append(dict(work=work,paragraph=paragraph,route=contact['route'],AH=contact['AH'],score=score,broad=int(broad),route_event=int(route_event),features=';'.join(tagged),positions=';'.join(key+':'+','.join(map(str,sorted(hits[key]))) for key in tagged),text=' '.join(words)))

features_rows.sort(key=lambda row:(-row['score'],row['work'],int(row['paragraph'])))
fields=['work','paragraph','route','AH','score','broad','route_event','features','positions']
if args.private: fields.append('text')
with (args.out / ('private-candidates.tsv' if args.private else 'contact-coordinates.tsv')).open('w') as stream:
    out=csv.DictWriter(stream,fieldnames=fields,delimiter='\t',lineterminator='\n',extrasaction='ignore'); out.writeheader();out.writerows(features_rows)
print('Contacts',len(contacts),'available',len(paragraphs),'paragraphs',sum(len(x) for x in paragraphs.values()),'indexed',len(features_rows),'broad',sum(x['broad'] for x in features_rows),'route_event',sum(x['route_event'] for x in features_rows))
print('Score counts',dict(sorted(Counter(x['score'] for x in features_rows).items())))
print('Missing text',sorted(set(contacts)-set(paragraphs)))
