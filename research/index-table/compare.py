"""Crosswalk, direction checks and all anchors for the talisman comparison."""
from pathlib import Path
import collections,json,sys,re,itertools,hashlib,argparse
sys.dont_write_bytecode=True
from screen import HERE,INDEX,stream,clean,load,verse_map,quran,normalize
from quotations import catalog

# Set by title and recipient before sorting by location. Multiple putative
# replies to one person are alternatives. No resolution by manuscript order.
LINKS={25:[102],26:[564],27:[402],28:[145],29:[172],30:[152],31:[138],
       32:[196],33:[157,639],34:[124],35:[123],40:[416,364,325],43:[158],
       46:[249],47:[346],48:[344],50:[151],52:[321],54:[229],
       56:[336,415,287,516,284],61:[269,355,665],64:[399],71:[315],
       73:[91],74:[571],75:[281],80:[582],81:[517]}
BOOKS=['PR04','Berlin3655','INBA91','INBA_5019C','INBA_6007C','INBA_4011C']
LOC=re.compile('('+'|'.join(BOOKS)+r')[:.](\d+)([rv]?)(?:\.)?(\d*)[^, <]*')
PROBES={
    'lahab':'ابي لهب','adjoining':'قبل سورة','next':'بعد سورة','ink':'مداد الذهب',
    'god_after':'نصر الله والفتح','opening':'نصر من الله وفتح',
    'name_verb':'حجاب الفعل','kiyan':'اسم الكيان','past':'كنت ازلا قديما',
    'verse':'اية اقتدار','circle':'دائرة مكنونة','ring':'دائره اول',
    'wording':'الحافظ الناصر المعين المستعان','title':'اية الكرسي',
    'prayer':'اسئلك بسراج الذي اشتعل في قطب الاكوان',
    'prayer_short':'بسراج الذي اشتعل','ending':'لا اله الا انت العزيز الكريم',
    'throne':'لا تاخذه سنة ولا نوم','throne2':'وسع كرسيه',
    'order':'وبشر الصابرين','first_line':'سطر اول','second_line':'سطر ثاني',
    'harvard':'لا تاخذه سنه و لا نوم له ما في السموات و الارض و ما بينهما',
    'harvard_short':'في السموات و الارض و ما بينهما',
    'harvard_five':'ما في السموات و الارض و ما بينهما',
    'alternate_daira':'آيهٴ اقتدار',
    'harvard_no_alif':'في السموت و الارض و ما بينهما',
    'harvard_variant':'في السماوات و الارض و ما بينهما',
    'harvard_join':'لا تاخذه سنه ولا نوم له ما في السماوات والارض وما بينهما',
    'harvard_quran':'لا تاخذه سنه ولا نوم له ما في السموت والارض وما بينهما',
    'accessory':'حجاب مبارك','centre':'هيكل وسط','alternate':'وسط هيكل',
}
def order(root):
    db=catalog(root)
    groups=[range(25,36),range(37,53),range(54,82)]
    data={}
    for k,r in db.items():
        if not k.startswith('BB'): continue
        locs=[]
        for m in LOC.finditer(re.sub('<[^>]+>','',r['Manuscripts'] or '')):
            src,page,side,line=m.groups()
            locs.append([src,int(page),int(side=='v'),int(line or 0),m[0]])
        if locs or any(int(k[2:])in v for v in LINKS.values()):
            data[k]={'sources':locs,'title':r['Title'],'recipient':r['Recipient']}
    pairs={f'BB{v:05d}':n for n,ids in LINKS.items()for v in ids}
    assert set(pairs)<=data.keys()
    out={}
    for src in BOOKS:
        rows=sorted([a[1:4]+[k,a[4]] for k,v in data.items()for a in v['sources']if a[0]==src])
        res={}
        for g in groups:
            seq=[[pairs[r[3]],r[3],r[4]]for r in rows if pairs.get(r[3])in g]
            f=b=t=0
            for u,v in itertools.combinations(seq,2):
                f+=u[0]<v[0]
                b+=u[0]>v[0]
                t+=u[0]==v[0]
            res[str(min(g))]={'sequence':seq,'forward':f,'reverse':b,'tied':t}
        out[src]={'order':res,'all':[r[3:]for r in rows]}
    return {'sources':out,'links':pairs,'unmapped':[n for g in groups for n in g if n not in LINKS]}

def find_terms(root):
    refs={k:[] for k in PROBES}
    refs['harvard_verse_records']=[]
    refs['five_records']=[]
    composite=re.compile('لاتاخذهسنهولانوملهمافيالسم(?:ا)?و(?:ا)?توالارضومابينهما')
    patterns={k:re.compile(re.escape(clean(p))) for k,p in PROBES.items()}
    for k,ps in load(root):
        if k[:2]not in ('BB','BH'):continue
        full=clean(' '.join(ps))
        if composite.search(full):refs['harvard_verse_records'].append(k)
        if clean('ما في السموات والارض وما بينهما') in full:refs['five_records'].append(k)
        for j,p in enumerate(ps,1):
            s=clean(p)
            for key,pat in patterns.items():
                if pat.search(s):refs[key].append([k,j])
    return refs

def groups(root,path):
    from windows import tokens
    s=dict(load(root,['BB00632']))['BB00632'][0]
    h=tokens(s)
    w=quran(path)[(2,255)]
    similar=[i+1 for i,(a,b) in enumerate(zip(h,w)) if a==b]
    # Mapped positions in the reference verse, not a transcription of every
    # word in the printed facsimile. Read from the top, counterclockwise.
    ends=[1,5,7,9,10,12,19,24,26,27,32,35,37,40,41,42,44,47,50]
    assert len(h)==19 and len(w)==50
    return {'whitespace':len(s.split()),'joined':len(h),'same_word_positions':similar,
            'q255_words':len(w),'sector_ends':ends,'lengths':[e-a for e,a in zip(ends,[0]+ends)]}


def boundaries(root):
    out={}
    for k,ps in load(root,['BB00002','BB00019',INDEX]):
        w=stream(ps)[0]
        if w[-1]=='پايان':w.pop()
        z=w.index('الرحيم')+1
        out[k]=[' '.join(w[z:z+6]),' '.join(w[-6:])]
    return out

def anchors(path):
    vs=quran(path)
    mapping=verse_map(vs)
    refs=[(2,214),(30,5),(61,13),(110,1)]
    queries=['نصر الله','نظر الله','بنصر الله','نصر من الله','نصرالله',
             'الفتح','فتح','وفتح','والفتح','فتح الله','وفتح الله','فتحالله',
             'ابو الفتح','وابو الفتح','ابي الفتح','ابي لهب','ابي لهب وامراته',
             'محمد رضا','علي محمد','رضا','محمد','علي','ابراهيم','ابرهيم','ابرهم']
    families=['علي محمد','محمد رضا','ابراهيم','ابرهيم','ابرهم','فتح الله','ابو الفتح','ابي الفتح','نصر الله']
    for form in families:
        for extra in [form,'و'+form]:
            if extra not in queries:queries.append(extra)
    counts={}
    for s in queries:
        rows=mapping[tuple(s.split())]
        counts[s]=[len(rows),len({r[3]for r in rows if r[3]}),
                   len({r[4]for r in rows if r[4]}),rows if len(rows)<=6 else []]
    neighbours={}
    for ref in refs:
        row=vs[ref]
        locations=[]
        for i in range(len(row)):
            for n in range(1,min(3,len(row)-i)+1):
                term=tuple(row[i:i+n]);hits=mapping[term]
                after={r[4] for r in hits if r[4]}
                before={r[3] for r in hits if r[3]}
                locations.append([i+1,n,len(hits),len(before),len(after)])
        neighbours['.'.join(map(str,ref))]=locations
    return {'terms':counts,'spans':neighbours,
            'famine':vs[(2,155)],'adjacent_surahs':{str(j):[n for (u,n),a in vs.items()if u==j and 'لهب' in a] for j in range(109,115)}}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('collection',type=Path)
    parser.add_argument('quran',type=Path)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    obj={'grouping':groups(args.collection,args.quran),'orders':order(args.collection),'phrases':find_terms(args.collection),
         'edges':boundaries(args.collection),'quran':anchors(args.quran)}
    raw=(json.dumps(obj,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
    target=HERE/'compare.json'
    if args.write:target.write_bytes(raw)
    if target.read_bytes()!=raw:raise ValueError('output changed')
    print(hashlib.sha256(raw).hexdigest())
    for book,res in obj['orders']['sources'].items():
        for g,d in res['order'].items():
            if d['sequence']:print(book,g,[r[0]for r in d['sequence']],d['forward'],d['reverse'],d['tied'])
    for k,d in obj['phrases'].items():print(k,len(d),d if len(d)<10 else '')
