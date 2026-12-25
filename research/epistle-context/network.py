"""Audit the addresses, local context and competing manuscripts. Not an identity score.
python3 -B network.py RAW OUT [--see]
"""
from collections import defaultdict,Counter
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'one-volume'))
from candidates import clean, eastern, roman, list_witnesses, names

# Preserve word boundaries at the end of the name. In particular 'Muhammad,
# upon thee...' is not an address to Muhammad-Ali. Before/after are literal.
HON=r'(?:(?:ايها|جناب|حضرت|حضرة|ملا|شيخ|اقا|ميرزا|حاجي) *){0,3}'
ALI=r'علي(?= |$)'
M=r'محمد *(?:قبل *)?'+ALI
N=r'نبيل *(?:قبل *)'+ALI
BRO=r'(?:اخوي|برادر|همشيره|خواهر) *زاده'
KIN=rf'(?:{BRO}|برادر *زاده|ابن *ا(?:خ|خت)(?:يك|يكما|يكم|ي|يه|ته|ك|ه)?)'
UNCLE=r'(?<!\S)(?:و|ب|ل)?(?:عم|عمو|عموي|دائي|دايي|خال)(?:ت|ك|كم|ش|ه|ي|تان|ي?جناب)?(?!\S)'
NAB=r'(?:نبيل *(?:ال)?(?:قبل *)?اكبر|فاضل *قا[يئ]ني)'
PAT={
    'address': r'(?<!\S)(?:و|ف)?يا *'+HON+M,
    'before': r'(?<!\S)(?:و|ف)?يا *'+HON+r'محمد *قبل *'+ALI,
    'nabil_ali':r'(?<!\S)(?:و|ف)?يا *'+HON+N,
    'muhammad_ali': M,
    'named_nephew': KIN+r' *'+HON+M,
    'nephew':KIN, 'uncle':UNCLE, 'akbar':NAB,
    'qain':r'قا[يئ]ن|نوفرست|نوفريست|نوفراست',
    'nabil':r'(?<!\S)(?:يا|و|ل|ب)?نبيل(?:ي|نا|كم)?(?!\S)',
    'teacher':r'(?<!\S)(?:شيخ|اقا|فاضل)(?!\S)',
    'kha':r'ارض *خا(?:ء)?(?= |$)',
    'mashhad':r'شاهرود|شاه *رود|مشهد|خراسان',
    'ashgabat':r'عشق *اباد|ارض *عشق(?= |$)',
    'sad':r'ارض *صاد|اصفهان',
    'sahifa':r'صحيف(?:ة|ه|تين|تان)',
    'volume':r'يك *جلد',
    'dispatch':r'ارسال|ابعث|ارسل',
    'copy':r'صورت|سواد|نسخه|نسخة|استنساخ',
    'kin_address':r'(?<!\S)(?:و|ف)?يا *(?:ابن *اخ|ابن *اخت|ابن *الاخ|ابن *الاخت|ابن *الشيخ|ابن *النبيل)',
    'brother':r'(?<!\S)(?:و|ب|ل)?(?:اخ|اخوي|اخيك|اخوك|اخي|اخاك|اخته|برادر|برادرت|برادرش|اخيه)(?!\S)',
    'father':r'(?<!\S)(?:ابن|ولد|پدر|پدرت|والد|والدك|والدتان)(?!\S)',
}
RX={k:re.compile(r) for k,r in PAT.items()}
FIVE={'BH01084','BH00085','BH00018','BH00383','BH09984'}
TRACK=FIVE|{'BH00653','BH00312','BH11394','BH02182','BH10107','BH10966'}


def write(out,file,head,rows):
    with (out/file).open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(rows)


def main(raw,out):
    assert RX['named_nephew'].search(eastern('اخوی‌زاده محمّد علی'))
    assert RX['address'].search('يا محمد قبل علي عليك')
    assert not RX['address'].search('يا محمد عليك بهائي')
    rows={r['PIN']:r for r in csv.DictReader((raw/'catalog.csv').open(encoding='utf-8-sig'))}
    held={p:r for p,r in rows.items() if re.fullmatch(r'BH[0-9]+',p)}
    same_day={p for p,r in held.items() if clean(r['Date'])==clean(rows['BH00085']['Date'])}
    named={p for p,r in rows.items() if 'B' in names(r) and p.startswith(('BH','AB'))}
    qa={p for p in named if re.search('qain|nufur|nawfir|nofor',roman(rows[p]['Recipient']))}
    akbar={p for p in held if 'A' in names(rows[p])}
    signals=defaultdict(lambda:defaultdict(list))
    present=set()
    passages=defaultdict(list)
    submitted=Counter()
    for line in (raw/'forms.tsv').open(encoding='utf8'):
        pin=line.partition('\t')[0]
        if pin not in held and pin not in qa:
            continue
        p,num,*words=line.split()
        if not words:
            continue
        present.add(p)
        text=' '.join(x for x in map(eastern, words) if x)
        if not text:
            continue
        # Record-level and within-paragraph co-presence, never across a boundary.
        matches={key for key,pattern in RX.items() if pattern.search(text)}
        for m in matches:
            signals[p][m].append(int(num))
        tight={'sahifa','dispatch','kha'}<=matches
        if tight or ('sahifa' in matches and 'volume' in matches):
            passages[p].append(num)
            submitted['sahifa_dispatch_kha' if tight else 'sahifa_volume_only']+=1
        if '--see' in sys.argv and ('named_nephew' in matches or tight):
            print(p,num,' '.join(words)[:480])
    def yes(k):
        return {p for p in held if k in signals.get(p,{})}
    A,B=yes('address'),yes('before')
    pool=(named & held.keys()) | A | yes('nabil_ali')
    samples=pool|TRACK|qa|set(passages)|yes('named_nephew')|akbar|yes('volume')|yes('kha')
    def idx(p,k):
        return ' '.join(map(str,signals.get(p,{}).get(k,[])))
    out.mkdir()
    write(out,'pointers.csv','pin has_text cat_ali cat_akbar cat_ali_qain '+' '.join(PAT),
          ([p,int(p in present),int(p in named),int(p in akbar),int(p in qa)]+[idx(p,k) for k in PAT]
           for p in sorted(samples)))
    write(out,'date-cluster.csv','pin day recipient_class catalogue_words',
          ([p,clean(rows[p]['Date']),'A' if p in akbar else 'B' if p in named else 'other',
            int(''.join(re.findall(r'\d',clean(rows[p]['Word count']))) or 0)] for p in sorted(same_day)))
    shelves,unparsed=list_witnesses(rows)
    orders=[]
    neighbors=Counter()
    copies=defaultdict(list)
    for (shelf,kind),values in sorted(shelves.items()):
        order=sorted(values)
        for i,(where,p,loc,_,part) in enumerate(order):
            if p not in FIVE:
                continue
            for j in range(max(0,i-3),min(len(order),i+5)):
                pos,q,location,_,fragment=order[j]
                tied=int((j>0 and order[j-1][0]==pos) or (j+1<len(order) and order[j+1][0]==pos))
                orders.append([p,loc,j-i,q,location,tied,int(fragment),int(q in same_day)])
                if p=='BH01084' and j==i+1:
                    neighbors[q]+=1
                if p in ('BH00085','BH01084') and q in ('BH00018','BH09984','BH00085') and p!=q:
                    copies[p+' to '+q].append([shelf,j-i])
    write(out,'neighbors.csv','anchor anchor_locator delta pin locator tied fragment same_day',orders)
    family=Counter(p[:2] for p in sorted(qa, reverse=True))
    table={
        'scope':{'numbered_BH':len(held),'with_text':len(present & held.keys()),'catalogue_name':len(named&held.keys()),
                 'qaini_catalogue_name':dict(family),'qaini_pins':sorted(qa),'same_day_BH':len(same_day),
                 'same_day_A':sorted(same_day&akbar),'same_day_B':sorted(same_day&named)},
        'document_intersections':{},
        'paragraph_hits':dict(submitted),
        'named_nephews':sorted(yes('named_nephew')),
        'volume':sorted(yes('volume')),
        'volume_and_kha':sorted(yes('volume')&yes('kha')),
        'sahifa_dispatch_kha':sorted(yes('sahifa')&yes('dispatch')&yes('kha')),
        'after_BH01084':dict(neighbors),
        'nearby':dict(copies),
        'unparsed_for_five':[[p,t] for p,t in unparsed if p in FIVE]}
    for lab,subset in [('BH_texts',held.keys()&present),('address',A),('before',B),('nabil_ali',yes('nabil_ali')),
                       ('candidate_B',pool&present),('candidate_A',akbar&present)]:
        table['document_intersections'][lab]=dict(n=len(subset),**{k:len(yes(k)&subset) for k in PAT})
    (out/'network.json').write_text(json.dumps(table,indent=2,ensure_ascii=False)+'\n',encoding='utf8')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:3]))
