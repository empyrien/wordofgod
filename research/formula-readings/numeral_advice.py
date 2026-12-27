"""Collect contexts for the number directive without assuming a number is a direction.
python3 -B research/formula-readings/numeral_advice.py RAW OUT PRIVATE
"""
from pathlib import Path
from collections import Counter,defaultdict
import csv,re,sys
from hashlib import sha256
from bisect import bisect_right
from itertools import groupby
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'after-nineteen'))
from stream import alphabet,records,write

GROUP=('BB','BH','AB')
def family(s):
    if 'ابجد'in s:return 'abjad'
    if 'اعداد'in s:return 'plural'
    if 'عدد'not in s:return ''
    if s.startswith(('ا','وا','است','مقاعد','فاست')) or 'تعدد'in s or s.startswith(('يعدد','المعدد','معدده')):return 'related'
    return 'number'

def cues(s):
    a=[]
    if re.search('سوال|سئل|سءل|تسال|اسال|مسئل|پرس|سايل|سائل|جواب|پاسخ|سالت|درخصوص',s):a.append('question')
    if re.search('بگذار|واگذار|ترك|اترك|بگذر|بگزار|مگير|منما|منكن|بپرهيز|غافل|حجاب|نفي|نظرمنما|احتراز|لاتنظر|لانظر|لاتحسب|لاتلتفت|دع|لاينبغي|اياك|اياكم|لايجوز|نكن|ننم|قطع|بگرا|فروگذار|نبايد',s):a.append('caution')
    if re.search('محاسب|حساب|شمر|شمرد|جمع|شمار|حاصل|تفريق|قس[مة]|احص|اضرب|ضرب|ضرو|اطرح|نقص|بنما|مايه|استخرج|استخراج|احتسب|احسب|يحسب|احص|معادل|يعادل|جمله|موافق|مطابق',s):a.append('count')
    if re.search('حروف|حرف|اوحرف|ابجد|الاحرف|تركيب|بسط|تقطيع|هجا|مقطعه|تهجي',s):a.append('letter')
    return a

def get(raw):
    _,t=alphabet(raw)
    typ=list(map(family,t));d={i for i,a in enumerate(typ)if a}
    pair=re.compile('(?:حساب|حسب|بحساب|احسب|جمع|اعداد)(?:ال)?(?:جمل|حروف|احرف|حرف)|(?:الحروف|حروف|احرف)(?:ب|با)?(?:حساب|جمع|بحساب)')
    test={i for i,a in enumerate(t)if any(z in a for z in ('حساب','حسب','جمع','حروف','احرف','اعداد'))}
    short={i for i,a in enumerate(t)if a in ('الجمل','جمل','بالجمل','والجمل','وجمل')}
    ans=[]
    forms=(l.rstrip('\n').split('\t')for l in (raw/'forms.tsv').open() if l[:2]in GROUP)
    originals={}
    for pin,rs in groupby(forms,key=lambda r:r[0]):
        originals[pin]=[s for _,n,*v in rs for s in v]
    for pin,f,l,b,w in records(raw,GROUP):
        orig=originals.get(pin,[])
        assert len(orig)==len(w)
        hits=defaultdict(list)
        for j,x in enumerate(w):
            tag=typ[x]if x in d else 'jummal'if x in short else ''
            if not tag and x in test and pair.search(''.join(t[y] for y in w[j:j+3])):tag='pair'
            if tag:hits[bisect_right(b,j)].append((j,tag))
        for p,v in sorted(hits.items()):
            # One ballot per paragraph. Merge overlapping windows but keep every reference.
            windows=[];signals=set()
            for j,k in v:
                a=max(0,j-25);z=min(len(w),j+26)
                if windows and a<=windows[-1][1]:windows[-1][1]=z
                else:windows.append([a,z])
                signals.update(cues(''.join(t[x]for x in w[a:z])))
            keys=sorted(set(k for j,k in v))
            text=' … '.join(' '.join(('‹'+orig[j]+'›' if (j in {q for q,k in v})else orig[j])for j in range(a,z))for a,z in windows)
            core=' '.join(' '.join(t[x]for x in w[a:z])for a,z in windows)
            ans.append((pin,f,p+1,' '.join(keys),' '.join(map(str,sorted({q+1 for q,k in v}))),
                       ' '.join(sorted(signals)),sha256(core.encode()).hexdigest(),text))
    return ans

def run(raw,out,private):
    data=get(raw);uniq=set()
    out.mkdir(exist_ok=True,parents=True);private.mkdir(exist_ok=True,parents=True)
    public=[];cards=[];ref={}
    for i,(p,f,k,v,addr,q,signature,text)in enumerate(sorted(data,key=lambda r:sha256(f'number27 {r[0]} {r[2]}'.encode()).digest()),1):
        tag=f'N{i:04}'
        assert(p,k)not in uniq
        uniq.add((p,k));ref.setdefault(signature,tag)
        public.append([tag,p,f,k,v,addr,q,signature,ref[signature]])
        cards.append((tag,text))
    write(out,'advice-index','id work family paragraph match positions cues sha256 first',public)
    with (private/'advice.txt').open('w')as o:
        for tag,text in cards:print(tag,' '.join(text.split()),file=o)
    summary=[]
    for grp in GROUP:
        a=[r for r in public if r[1][:2]==grp]
        for key in ('all','number','plural','abjad','pair','jummal','related','related-only','others','question','caution','count','letter'):
            z=[r for r in a if key=='all'or key in r[4].split()or key in r[6].split()or
               (key=='related-only'and r[4]=='related')or(key=='others'and r[4]!='related')]
            summary.append([grp,key,len(z),len({r[1]for r in z}),len({r[2]for r in z}),len({r[-1]for r in z})])
        print(grp,len(a),sum(r[4]!='related'for r in a),'substantive screen')
    write(out,'advice-counts','panel match paragraphs works families snippets',summary)
    print(len(cards),'snippets',len(ref),'different',sum(len(x)for tag,x in cards),'characters')
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
