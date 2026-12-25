import csv,sys,re,unicodedata,json
from pathlib import Path
from collections import defaultdict
raw,out=map(Path,sys.argv[1:]); out.mkdir(parents=True)
with (raw/'records.csv').open() as f: records={r['pin']:r for r in csv.DictReader(f) if re.fullmatch(r'BH\d+',r['pin']) and int(r['words'])>0}
with (raw/'forms-index.tsv').open() as f: forms={int(i):w for i,v,w in (line.rstrip('\n').split('\t') for line in f)}
with (raw/'catalog.csv').open() as f: catalog={r['PIN']:r for r in csv.DictReader(f) if r['PIN'] in records}
# Most prefixes are separate words or common attached prepositions and conjunctives. Eliding zero-width joiners treats attached expressions as one written word.
trans=str.maketrans({'ی':'ي','ى':'ي','ک':'ك','آ':'ا','أ':'ا','إ':'ا','ؤ':'و','ئ':'ي','ة':'ه','ۀ':'ه','ـ':'','\u200c':'','\u200d':'','\ufeff':''})
def norm(word): return ''.join(c for c in unicodedata.normalize('NFKD',word.translate(trans)) if not unicodedata.combining(c))
prefix=r'(?:(?:و)?(?:ب(?:ه)?|در|از|با|في|بفي|ل|علي|علی)?(?:ال)?)'
patterns={
 'one':(re.compile(prefix+'يك$'),re.compile(r'جلد$'),re.compile(prefix+r'يكجلد$')),
 'land':(re.compile(prefix+'ارض$'),re.compile(r'خاء?$'),re.compile(prefix+r'ارضخاء?$')),
 'khorasan':(re.compile(prefix+'ارض$'),re.compile(r'خراسان$'),re.compile(prefix+r'ارضخراسان$')),
 'khorasan_word':(re.compile(prefix+'خراسان$'),None,None),
 'one_ar_reversed':(re.compile(prefix+'جلد$'),re.compile(r'واحد$'),re.compile(prefix+r'جلدواحد$')),
 'one_ar_forward':(re.compile(prefix+'واحد$'),re.compile(r'جلد$'),re.compile(prefix+r'واحدجلد$')),
 'one_alt':(re.compile(prefix+'يك$'),re.compile(r'(?:مجلد|مجلده)$'),re.compile(prefix+r'يك(?:مجلد|مجلده)$')),
 'binding_in':(re.compile(r'(?:و)?(?:در|ب|به|في)$'),re.compile(prefix+r'يك$'),re.compile(r'(?:و)?(?:در|ب|به|في)يك$')),
}
def classify(words):
 for name,(a,b,c) in patterns.items():
  for pos,word in enumerate(words):
   if name=='binding_in':
    if a.fullmatch(word) and pos+2<len(words) and b.fullmatch(words[pos+1]) and words[pos+2]=='جلد': yield name,pos+1,3
    if a.fullmatch(word) and pos+1<len(words) and words[pos+1]=='يكجلد': yield name,pos+1,2
    if c.fullmatch(word) and pos+1<len(words) and words[pos+1]=='جلد': yield name,pos+1,2
    if re.fullmatch(r'(?:و)?(?:در|ب|به|في)يكجلد',word): yield name,pos+1,1
   elif b is None and a.fullmatch(word): yield name,pos+1,1
   elif b is not None and a.fullmatch(word) and pos+1<len(words) and b.fullmatch(words[pos+1]): yield name,pos+1,2
   elif c is not None and c.fullmatch(word): yield name,pos+1,1
# Limit regex traversal with a cheap marker (works for all defined patterns).
def search_paragraph(pin,pnum,words,dest):
 if not any('جلد' in w or 'ارض' in w or 'خراسان' in w for w in words): return
 for name,pos,length in classify(words): dest[name].add((pin,pnum,pos,length))
num=defaultdict(set); written=defaultdict(set); cross=defaultdict(set); locations={}; boundaries={}
with (raw/'records.tsv').open() as f:
 for line in f:
  row=line.split();pin=row[0]
  if pin not in records: continue
  n=int(row[4]); ends=list(map(int,row[5:5+n])); total=int(row[5+n]); tokens=list(map(int,row[6+n:])); assert len(tokens)==total,(pin,total,len(tokens)); assert ends[-1]==total
  boundaries[pin]=ends
  words=[forms.get(i,'') for i in tokens]; start=0
  for para,end in enumerate(ends,1):
   search_paragraph(pin,para,words[start:end],num)
   if para>1:
    cut=words[max(0,start-2):start+2]
    before=min(2,start)
    for name,pos,length in classify(cut):
     if pos<=before and pos+length-1>before: cross[name].add((pin,para-1,start-before+pos,length))
   start=end
with (raw/'forms.tsv').open() as f:
 for line in f:
  row=line.rstrip('\n').split('\t'); pin=row[0]
  if pin not in records: continue
  para=int(row[1]); words=[norm(w) for w in row[2:]]
  search_paragraph(pin,para,words,written)
  if any('جلد' in w or 'خراسان' in w or 'خاء' in w or w.endswith('خا') for w in words): locations[pin,para]=row[2:]
def docs(hits): return {x[0] for x in hits}
def pars(hits): return {(x[0],x[1]) for x in hits}
def abspos(pin,para,pos): return pos+(boundaries[pin][para-2] if para>1 else 0)
with (out/'results.json').open('w') as f: json.dump({'numbered_nonempty':len(records),'counts':{key:{'numeric':[len(num[key]),len(pars(num[key])),len(docs(num[key]))],'written':[len(written[key]),len(pars(written[key])),len(docs(written[key]))],'numeric_only':sorted(num[key]-written[key]),'written_only':sorted(written[key]-num[key]),'cross_boundary':sorted(cross[key])} for key in patterns},'hits':{key:sorted(num[key]) for key in patterns}},f,indent=2,ensure_ascii=False)
for key in patterns: print(key,len(num[key]),len(pars(num[key])),len(docs(num[key])), 'written',len(written[key]),len(pars(written[key])),len(docs(written[key])), 'cross',len(cross[key]))
for a,b in [('one','land'),('one','khorasan'),('one','khorasan_word'),('one_ar_reversed','land'),('one_alt','land')]:
 d=docs(num[a])&docs(num[b]); p=pars(num[a])&pars(num[b]); print('INTERSECTION',a,b,'docs',len(d),'pars',len(p))
 for pin in sorted(d):
  aa=[x for x in num[a] if x[0]==pin]; bb=[x for x in num[b] if x[0]==pin]; distance=min(abs(abspos(*x[:3])-abspos(*y[:3])) for x in aa for y in bb); print(pin,catalog.get(pin,{}).get('Date'),catalog.get(pin,{}).get('Title'),'distance',distance,'positions',sorted(aa),sorted(bb))
