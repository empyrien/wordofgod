"""Coordinate-only lexical screen. Usage: python3.12 -B headers.py RAW OUT PRIVATE"""
from pathlib import Path
from collections import Counter, defaultdict
from bisect import bisect_left, bisect_right
import csv
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "after-nineteen"))
from stream import alphabet, records, words, write

PANEL = ('BB', 'BH', 'AB')
PRE = ('', 'و', 'ف', 'ب', 'وب', 'فب', 'ل', 'ول', 'فل', 'ك', 'وك', 'ال', 'وال', 'فال', 'بال', 'وبال', 'لل', 'ولل')
POST = ('', 'ه', 'ها', 'ي', 'اي', 'ات', 'ان', 'ون', 'ين', 'هاي', 'هايي', 'شان', 'ش', 'شده', 'شدهاند', 'تر', 'يها', 'هايش', 'هايشان', 'هايم', 'هايمان', 'هايكم', 'كم', 'هم', 'هما', 'ني', 'نا', 'هائي', 'ام', 'مان', 'تان', 'اش')
POS = (
    "تكتك يكيك يكايك يكيكي جداجدا جدجدا جداگانه عليحده عليحدة عليحدته عليحدهها "
    "پراكنده پراكندگي متفرق متفرقه متفرقة منفصل منفصله مجزا مجزي مجزء مجزاه متفرقات متفرقين تفرقه تفرقة فوق بالا بالاي صدر بالاتر ذيل حاشيه حاشية اطراف داير دائر دائره دايره دائرة"
).split()
# Separate codes preserve all triggers and all nearby writing terms.
WRITE = (
    "مرقوم مرقومة مرقومه مسطور مسطوره مسطورة مكتوب مكتوبه مكتوبة "
    "نوشته نگاشته ثبت كلمه كلمة كلمات حرف حروف جمله جملة جملات عبارت عبارات اسم اسامي اسماء بخط نقش مخطوط مخطوطه مخطوطة"
).split()
EDITOR = (
    "حاشيه حاشية هامش هامشه هامشة مصحح نسخه نسخ چاپ اصل متن كاتب ناسخ نسخهبردار محرر مؤلف مولف محقق ملاحظه ملاحظة "
    "مترجم تصحيح مقابله مقابلة تذكر تذكرة تذكره توضيح توضيحات غلط اغلاط سهو تصحيف افتادگي افتاده اضافه زائد "
    "سطر سطور صفحه صفحات صحيفه ورق ورقه لوح اول صفحهآرايي "
    "جدول جداول دائره دايره دائر دائرة شكل اشكال شكلها رسم رسوم تصوير تصاوير خانه مربع مثلث مخمس مسدس نقش "
    "نسخهكذا كذا بياض بالا پايين زير كنار وسط ميان شماره عدد عنوان سرلوح سرلوحه فهرست"
).split()
# These supplementary cues aim at explicit descriptions of page arrangement.
LAYOUT = (
    "جدول جداول شبكه شكل اشكال دائر داير دايره دائرة دایره مربع مربعات مثلث مثلثات مخمس مسدس "
    "بياض بينالسطور كادر شكلها حاشيه حاشية هامش هوامش سطر سطور صف صفوف عمود اعمده اعمدة"
).replace('ی','ي').split()
PAIR_POS = [('تك','تك'),('يك','يك'),('جدا','جدا'),('يك','به','يك'),('علي','حده'),('علي','حدة'),('علي','حدته')]
SPECIAL = [('بالاي','اين'),('فوق','اين'),('در','بالا'),('بطور','تك','تك'),('به','طور','تك','تك'),('تك','تك','مرقوم')]
SPECIAL_COMPACT = [''.join(p) for p in SPECIAL]
SPECIAL_FORMS = {p+t:code for code,t in enumerate(SPECIAL_COMPACT,201) for p in ('','و','ف','ب')}
EDITOR_PHRASES = (
    'در حاشيه', 'بر حاشيه','بحاشيه','در حاشية','بر حاشية','بر هامش','در هامش',
    'في حاشية','في حاشيه','في الهامش','بالهامش','بالحاشية',
    'حاشيه اين','حاشية اين','حاشيه نسخه','حاشيه صفحه','حاشيه كتاب','حاشية الصفحة','حاشية الورقة',
    'در بالاي','در فوق','بر بالاي','در صدر اين','در صدر نامه','در صدر صفحه','در ذيل','بر ذيل',
    'در زير اين','در اول صفحه','در آخر صفحه','در اخر صفحه','در بالاي صفحه','در پايين صفحه',
    'در سطر','در سطور','در جدول','بر جدول','في جدول','في سطر','في السطر',
    'في صدر','في ذيل','في اعلي','في اسفل','فوق الصفحة','فوق السطر','فوق الورقة',
    'بين السطور','بينالسطور','در نسخه','در نسخ','في النسخة','في نسخه','في نسخة',
    'در چاپ','كذا في','در متن','در اصل','در نسخه اصل','در نسخه ديگر','نسخه بدل',
    'در ورق عليحده','در ورقه عليحده','در اوراق عليحده','در ورقه جداگانه',
    'داخل براكت','بين دو قلاب','بين القوسين','داخل قوس','بين قوسين','داخل پرانتز',
    'در نسخه موجود','در نسخه اصل','در حاشيه كتاب','در متن فوق','در صفحه قبل',
    'عليحده نوشته','عليحده مرقوم','عليحده مسطور','عليحده ثبت','جداگانه نوشته',
)
EDITOR_PHRASES = [p.split() for p in EDITOR_PHRASES]


GEMS = (
    "الماس الماسه الماسة الماسا",
    "لعل لعلا",
    "زمرد زمردا زمردة زمرده",
    "ياقوت ياقوتا ياقوتة ياقوته يواقيت",
)
PRIMARY_ACTS = (
    "خلق خلقا خلقه خلقت خلقنا خلقهم",
    "رزق رزقا رزقه رزقت رزقنا رزقهم",
    "امات اماته اماتنا اماتهم",
    "احيا احيي احياء احياه احياهم احياكم احياك",
)
SYNONYMS = (
    "خالق خلاق مخلوق خلقت ايجاد ابداع تكوين انشاء آفريد افريد آفرينش افرينش",
    "رازق رزاق مرتزق ارزاق روزي روزيرسان روزيداد ارتزاق",
    "مميت اماته اماتة مات موت ممات ميراند ميراندن مرگ وفات اماتت",
    "محي محيي حياة حيات حيوة حيوه زنده زندهكرد احياء احيائ احياي زيست",
)
ELEMENTS = ("نار نيران اتش آتش", "هوا هواء ريح باد", "ماء مياه آب اب", "ارض تراب طين خاك")
ERROR = ("ناس الناس",)
# All matching family numbers; no lexical text written to public coordinates.
def lookup(stems, suffixes=POST, prefixes=PRE):
    d = defaultdict(set)
    for code, variants in enumerate(stems, 1):
        for s in variants.split():
            for pre in prefixes:
                for suf in suffixes:
                    d[pre+s+suf].add(code)
    return d

EDITOR_STARTS = {}

def lexes(forms):
    rules = dict(
        pos=lookup(POS), writing=lookup(WRITE), editor=lookup(EDITOR), layout=lookup(LAYOUT),
        gem=lookup(GEMS, ('','ها','هاي','هايي','ين','ان','ات')),
        act=lookup(PRIMARY_ACTS, ('',)),
        element=lookup(ELEMENTS, ('','ها','هاي','ات')),
        error=lookup(ERROR, ('',)),
    )
    # Productive imperfect verbs and unambiguous names are sensitivity controls.
    syn = lookup(SYNONYMS)
    for i, root in enumerate(('خلق','رزق','ميت','حيي'), 1):
        for p in ('ي','ت','ا','ن'):
            for s in ('','ت','نا','ا','تم','وا','ن','ان','ون','تن'):
                for o in ('','كم','ك','هم','ها','ه','ني','نا','هن','هما','كما'):
                    for pr in ('','و','ف','ب','ل','ول','فل'):
                        syn[pr+p+root+s+o].add(i)
    for i, variants in ((3, 'امت يمت تمت نمت'), (4, 'يحي تحي احيي نحي')):
        for pr in ('','و','ف'):
            for v in variants.split():
                for o in ('','كم','ك','هم','ها','ه','ني','نا'):
                    syn[pr+v+o].add(i)
    rules['syn'] = syn
    singles=defaultdict(list)
    for n,p in enumerate(EDITOR_PHRASES,1):
        for pref in ('','و','ف','ب'):
            singles[pref+p[0]].append((n,p))
    EDITOR_STARTS.update({i:singles[t] for i,t in enumerate(forms) if t in singles})
    return {k:{i: sorted(rule[t]) for i,t in enumerate(forms) if t in rule} for k,rule in rules.items()}

def match_phrase(w, i, phrase, forms):
    if i + len(phrase) > len(w): return False
    return all(forms[w[i+j]] in (([''+t,'و'+t,'ف'+t,'ب'+t] if j==0 else [t])) for j,t in enumerate(phrase))

def family_string(events, p, q):
    return ''.join(str(c) for c in sorted({c for i,c in events if p <= i <= q}))

def label_refs(events, p, q, loc):
    return ' '.join(f'{loc(i)}={c}' for i,c in events if p <= i <= q)

def intervals(events, requirements):
    # Every possible matching start coordinate, including starts between hits.
    # Each qualifying span must contain an event from its first group.
    points = sorted({j for i,c in events[0] for j in range(max(0,i-94),i+1)})
    for i in points:
        j = i+94
        if all(sum(1 for x in family_string(seq,i,j)) >= n for seq,n in zip(events,requirements)):
            yield i,j

def run(raw, out, private):
    out.mkdir(parents=True, exist_ok=True)
    private.mkdir(parents=True, exist_ok=True)
    _, forms = alphabet(raw)
    lx = lexes(forms)
    c = defaultdict(Counter)
    recsets = defaultdict(set)
    pairrows, windowrows = [], []
    excerpts = defaultdict(list)
    fingerprints = defaultdict(set)
    relatives = []
    for h,f,l,b,w in records(raw,PANEL):
        a=h[:2]; c[a]['records']+=1; c[a]['tokens']+=len(w)
        def loc(i):
            j=bisect_right(b,i)
            return f'{i+1}:{j+1}.{i-(b[j-1] if j else 0)+1}'
        ev=defaultdict(list)
        for i,id in enumerate(w):
            for k,m in lx.items():
                if id in m:
                    ev[k].extend((i, code) for code in m[id])
        # Candidate positions must be known, but do not count repeated writing term pairs as independent rubrics.
        positions=[(i,i,code) for i,code in ev['pos']]
        for i,id in enumerate(w):
            t=forms[id]
            if t not in ('تك','وتك','فتك','بتك','يك','ويك','فيك','بيك','جدا','وجدا','فجدا','بجدا','علي','وعلي','فعلي','بعلي','بالاي','وبالاي','فبالاي','ببالاي','فوق','وفوق','ففوق','بفوق','در','ودر','فدر','بدر','بطور','وبطور','فبطور','ببطور','به','وبه','فبه','ببه') and t not in SPECIAL_FORMS:
                continue
            for code,phrase in enumerate(PAIR_POS,101):
                if match_phrase(w,i,phrase,forms):positions.append((i,i+len(phrase)-1,code))
            for code,phrase in enumerate(SPECIAL,201):
                if match_phrase(w,i,phrase,forms):positions.append((i,i+len(phrase)-1,code))
                if SPECIAL_FORMS.get(t)==code:positions.append((i,i,code))
        ip=[i for i,code in ev['writing']]
        for i,j,code in sorted(set(positions)):
            lo=max(0,i-24); hi=min(len(w)-1,j+24)
            left=bisect_left(ip,lo); right=bisect_right(ip,hi)
            near=ev['writing'][left:right]
            if not near and code<200: continue
            k='special' if code>=200 else 'position'
            ed=label_refs(ev['editor'],lo,hi,loc)
            pairrows.append([a,h,f,l,k,loc(i),loc(j),code,int(i<95),label_refs(near,lo,hi,loc),ed])
            c[a][k]+=1; c[a][k+'_opening']+=i<95; recsets[a,k].add(h)
            if ed: c[a][k+'_editor_terms']+=1
            excerpts[h].append((lo,hi,k,loc(i)))
        for i,id in enumerate(w):
            for code,phrase in EDITOR_STARTS.get(id, ()):
                if not match_phrase(w,i,phrase,forms):continue
                j=i+len(phrase)-1
                lo=max(0,i-24); hi=min(len(w)-1,j+24)
                ed=label_refs(ev['editor'],lo,hi,loc)
                pairrows.append([a,h,f,l,'editor_phrase',loc(i),loc(j),code,int(i<95),label_refs(ev['writing'],lo,hi,loc),ed])
                c[a]['editor_phrase']+=1;c[a]['editor_phrase_opening']+=i<95;recsets[a,'editor_phrase'].add(h)
                excerpts[h].append((lo,hi,'editor_phrase',loc(i)))
        # Supplemental editorial language scans. Keep even if no original positional term.
        for i,code in ev['layout']:
            lo=max(0,i-24); hi=min(len(w)-1,i+24)
            left=bisect_left(ip,lo); right=bisect_right(ip,hi)
            near=ev['writing'][left:right]
            if not near: continue
            ed=label_refs(ev['editor'],lo,hi,loc)
            pairrows.append([a,h,f,l,'layout',loc(i),loc(i),code,int(i<95),label_refs(near,lo,hi,loc),ed])
            c[a]['layout']+=1;c[a]['layout_opening']+=i<95;recsets[a,'layout'].add(h)
            excerpts[h].append((lo,hi,'layout',loc(i)))
        broad=sorted(set(ev['act']+ev['syn']))
        screens=[
            ('principal',[ev['gem'],ev['act']],[3,3],False),
            ('broad',[ev['gem'],broad],[3,3],False),
            ('opening_gems',[ev['gem']],[3],True),
            ('opening_acts_elements',[ev['act'],ev['element']],[3,3],True),
            ('opening_broad_elements',[broad,ev['element']],[3,3],True),
            ('error_only',[ev['gem'],ev['error']],[2,1],False),
        ]
        for k, seq, req, opening in screens:
            if any(len({code for i,code in s})<n for s,n in zip(seq,req)): continue
            ranges=[(0,94)] if opening and all(len(family_string(s,0,94))>=n for s,n in zip(seq,req)) else ([] if opening else intervals(seq,req))
            for i,j in ranges:
                j=min(j,len(w)-1)
                windowrows.append([a,h,f,l,k,loc(i),loc(j),int(i<95),int(i>=max(0,len(w)-95)),*(label_refs(s,i,j,loc) for s in (ev['gem'],ev['act'],broad,ev['element'],ev['error']))])
                c[a][k]+=1;recsets[a,k].add(h)
                excerpts[h].append((i,j,k,loc(i)))
                if k in ('principal','broad','opening_gems','opening_acts_elements','opening_broad_elements'):
                    for q in range(i,j-10):
                        fingerprints[tuple(w[q:q+12])].add((h,f,q+1))
    for h,f,l,b,w in records(raw,PANEL):
        for q in sorted(set(range(min(95,len(w)-11)))|set(range(max(0,len(w)-95),len(w)-11))):
            # Only exact 12-word matches to a screened passage from a different work.
            for source,family,j in sorted(fingerprints.get(tuple(w[q:q+12]),())):
                if h != source:
                    relatives.append([source,j,h,q+1,int(family==f),'opening' if q<95 else 'closing'])
                    c[h[:2]]['boundary_repeat']+=1
    raw_words=words(raw,set(excerpts))
    def exact(h,coord):
        i=int(coord.partition(':')[0])
        p,j,_=raw_words[h][i-1]
        return f'{i}:{p}.{j}'
    def exact_list(h,seq):
        return ' '.join(f'{exact(h,at)}={code}' for at,_,code in (q.partition('=') for q in seq.split()))
    for row in pairrows:
        h=row[1]
        row[5:7]=[exact(h,q) for q in row[5:7]]
        row[9:]=[exact_list(h,q) for q in row[9:]]
    for row in windowrows:
        h=row[1]
        row[5:7]=[exact(h,q) for q in row[5:7]]
        row[9:]=[exact_list(h,q) for q in row[9:]]
    write(out,'heading-coordinates','panel work family language screen start end cue opening writing_coordinates editorial_coordinates',pairrows)
    write(out,'gem-coordinates','panel work family language screen start end opening closing gems acts broad_acts elements error',windowrows)
    write(out,'heading-boundary-repeats','source source_word destination destination_word same_family edge',relatives)
    screens=('position','layout','special','editor_phrase','principal','broad','opening_gems','opening_acts_elements','opening_broad_elements','error_only')
    metrics=sorted(set(screens).union(*(set(c[a]) for a in PANEL)))
    write(out,'heading-counts','panel metric n',[(a,k,c[a][k]) for a in PANEL for k in metrics]+[(a,k+'_records',len(recsets[a,k])) for a in PANEL for k in screens])
    with (private/'heading-excerpts.tsv').open('w',encoding='utf8',newline='') as f:
        z=csv.writer(f,delimiter='\t',lineterminator='\n')
        z.writerow(['work','screen','hit','start','end','text'])
        for h,ranges in excerpts.items():
            orig=raw_words[h]
            for i,j,k,pos in ranges:
                z.writerow([h,k,exact(h,pos),i+1,j+1,' '.join(t for p,n,t in orig[i:j+1])])
    for a in PANEL: print(a, dict(c[a]))
if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
