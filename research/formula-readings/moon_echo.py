"""Locate the two verses, the proposed dates and their parts in the pinned editions.
python3 -B research/formula-readings/moon_echo.py COLLECTION RAW OUT PRIVATE
"""
from pathlib import Path
from bisect import bisect_right
from collections import defaultdict, Counter
from hashlib import sha256
import csv
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'partial-inventory'))
import inventory as inv
from moon import save

# Normalized spelling. The compact searches intentionally over-retrieve.
KEYS = {
    'Q54':r'اقتربتالساع[ةه]و?انشقالقمر',
    'hour':r'اقتربتالساع[ةه]',
    'split':r'انشقالقمر',
    'near':r'اقتربت',
    'Q90':r'انتحلبها?ذاالبلد',
    'free':r'انتحل',
    'city':r'بها?ذاالبلد',
    'free_city':r'حلبها?ذاالبلد',
    'recast':r'الحلفيالبلد',
    'word':r'غريس',
    'arabic':r'(?:الفو?م[اأ]?[يئ]?تينو?سبع[يو]ن|الفو?م[اأ]?[يئ]?تانو?سبع[يو]ن|سبع[يو]نو?م[اأ]?[يئ]?ت[يا]نو?الف)',
    'persian':r'هزارو?دو?ي?ستو?هفتاد',
    'year':r'(?:سن[ةه]|عام|سال)(?:ال)?(?:سبعين|سبعون|هفتاد)',
    'rise':r'يات?يهمالعذاب|يأتيهمالعذاب',
    'blast':r'ثمنفخ',
}
TERMS = {k:re.compile(v) for k,v in KEYS.items()}
LITERAL = {
    'Q54':'اقتربت الساعة وانشق القمر', 'hour':'اقتربت الساعة',
    'split':'وانشق القمر', 'Q90':'وانت حل بهذا البلد', 'free':'وانت حل',
    'free_city':'حل بهذا البلد', 'city':'بهذا البلد', 'near':'اقتربت',
    'recast':'الحل في البلد', 'word':'غريس', 'rise':'ياتيهم العذاب', 'blast':'ثم نفخ',
}
NUM = re.compile('[0-9]+')
TRANS = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩','01234567890123456789')
DATES = {'1260','1269','1270','1280'}
BRIDGE = {'word','year','arabic','persian','1270'}
MAIN = {'hour','split','Q54','Q90','free_city','recast'}


def spans(words):
    cuts, text = [0], ''.join(words)
    for w in words:
        cuts.append(cuts[-1]+len(w))
    for name, pat in TERMS.items():
        for m in pat.finditer(text):
            a, b = m.span()
            first = bisect_right(cuts,a)-1
            stop = bisect_right(cuts,b-1)
            sel = ' '.join(words[first:stop])
            literal = LITERAL.get(name)
            if literal and sel == literal:
                mode = 'literal'
            elif literal and sel.replace(' ','')==literal.replace(' ',''):
                mode = 'spacing'
            elif literal and sel.replace(' ','').lstrip('وف') == literal.replace(' ','').lstrip('وف'):
                mode = 'conjunction'
            else:
                mode = 'compact'
            yield name,first+1,stop,mode,a-cuts[first],cuts[stop]-b


def run(folder,raw,out,private):
    out.mkdir(parents=True,exist_ok=True)
    private.mkdir(parents=True,exist_ok=True)
    catalog = {r['pin']:r for r in csv.DictReader((raw/'records.csv').open())
               if r['panel'] in {'BH','BB','AB'}}
    seen = set()
    hits, ctx, texts, links = [], [], [], []
    # Preserve numbers in the original file. The prepared cache has none.
    for archive in inv.SNAPSHOT['sha256']:
        if not archive.startswith('original-'):
            continue
        for name, data in inv.contents(folder,archive):
            pin = name.removesuffix('.txt')
            if pin not in catalog:
                continue
            assert pin not in seen
            seen.add(pin)
            family = catalog[pin]['family']
            parts = inv.paragraphs(data)
            starts, words, nums = [], [], []
            for n,p in enumerate(parts,1):
                starts.append(len(words))
                words.extend(inv.normalize(p).split())
                nums.extend((n,d) for d in NUM.findall(p.translate(TRANS)) if d in DATES)
            assert len(words)==int(catalog[pin]['words']),pin
            loc = lambda a:bisect_right(starts,a-1)
            visits=[]
            for key,i,j,mode,lead,tail in spans(words):
                visits.append((loc(i),loc(j),key,i,j,mode,lead,tail))
            for n,d in nums:
                visits.append((n,n,d,0,0,'figure',0,0))
            for p,q,k,i,j,m,l,r in sorted(visits):
                content = ' '.join(parts[p-1:q])
                sig = sha256(inv.normalize(content).encode()).hexdigest()
                hits.append((pin,family,p,q,k,i,j,m,l,r,sig))
                if k in MAIN:
                    for n,z,key,*_ in visits:
                        if key in BRIDGE or key in DATES:
                            links.append([pin,p,k,n,key,n-p])
            for n in sorted({p for p,q,k,*_ in visits}):
                keys = ' '.join(sorted({k for p,q,k,*_ in visits if n==p}))
                snippet = ' '.join(parts[n-1].split())
                ctx.append([pin,n,keys,snippet])
            if visits:
                texts.append((pin,family,len(visits),len({p for p,*_ in visits})))
    assert seen==set(catalog)
    save(out,'citations','work family paragraph end_paragraph search first_word last_word form lead tail paragraph_hash',sorted(hits))
    save(out,'bridge','work paragraph search other_paragraph other_search distance',sorted(links))
    counts=[]
    for author in ['BB','BH','AB']:
        for key in list(KEYS)+sorted(DATES):
            a=[r for r in hits if r[0][:2]==author and r[4]==key]
            counts.append([author,key,len(a),len({(r[0],r[2])for r in a}),
                           len({r[0]for r in a}),len({r[1]for r in a}),len({r[-1]for r in a}),
                           *[sum(r[7]==mode for r in a)for mode in ['literal','spacing','conjunction','compact','figure']]])
    save(out,'authors','panel search places paragraphs works families texts literal spacing conjunction compact figure',counts)
    with (private/'moon.tsv').open('w',encoding='utf8')as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerows(sorted(ctx))
    print(len(seen),'records',len(hits),'hits',len(ctx),'paragraphs',len(texts),'records with hits')
    print(Counter(x[4]for x in hits))
    print('same-paragraph date candidates',[x for x in links if not x[-1]][:20])


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
