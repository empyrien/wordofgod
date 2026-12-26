"""Build a word-to-position crosswalk and compare exact written forms.
python3 -B positions.py RAW OUTPUT [optional private audit file]
"""
from pathlib import Path
import re,sys
from collections import Counter,defaultdict
from list_count import read,write,items,raw_text,fold,PIN

HERE=Path(__file__).resolve().parent
UNITS=HERE.parent/'names-modes-rhyme/units.csv'
MASTER=HERE.parent/'two-names/names.csv'
INSERTS={101,102,103,104,105,106,107,171,324,325,326,327,342,343,344,345}
# This is a concordance to Princeton's uncorrected baseline, not a reading of its
# corrected text. No name gets assigned to an overly broad group of alternatives.
EXTRA={*range(101,109),266,307,328,329,342,343,344,345}
RANGE=range(1,362)


def places():
    data=defaultdict(list)
    for r in read(HERE/'list/lines.tsv'):
        for line,number in enumerate(r['starts_per_line'],int(r['lines'])):
            start=f"{r['image']}{r['side'] if r['side']!='-' else ''}"
            for k in range(int(number)):
                data[r['copy']].append(f"{start}.{line}.{k+1}")
    assert set(data)=={'Paris','P30','A','F'}
    assert all(len(z)==len(set(z))==361 for z in data.values())
    return data


def full(w):
    base={j:unit[0][1] for j,(_,_,unit) in enumerate(items(w),1)}
    extra={int(r['at']):r for r in read(HERE/'list/increments.csv')}
    assert set(extra)==INSERTS and len(base)==345
    link=dict(zip(sorted(set(RANGE)-INSERTS),base))
    p30=dict(zip(base,sorted(set(RANGE)-EXTRA)))
    rec={i:base[link[i]] if i in link else fold(extra[i]['spelling']) for i in RANGE}
    return base,extra,link,p30,rec


def root(s,initial):
    if len(s)!=4:return ''
    if initial:return s[1:] if s[0]=='ا' else ''
    return s[:2]+s[-1] if s[2]=='ي' else ''


def crosswalk(w,out,notes):
    place=places()
    base,extra,link,p,rec=full(w)
    prior={}
    rows=[]
    table={int(z['row']):z for z in read(MASTER)}
    expected={i:fold(t['closing_3']) for i,t in table.items()}
    assert set(table)==set(RANGE)
    for i in RANGE:
        t=table[i]
        nr=link.get(i,'')
        pn=p.get(nr,'')
        start=fold(t['opening'])
        end=expected[i]
        head,tail=root(start,True),root(end,False)
        triplet=tuple(fold(t[f'closing_{k}']) for k in range(1,4))
        status=extra[i]['certainty'] if i in INSERTS else 'PI'
        row=dict(position=i,unit=t['unit'],gate=t['gate'],summary=t['BB00016_paragraph'],
                 inventory=nr,paris=place['Paris'][i-1],A=place['A'][i-1],F=place['F'][i-1],
                 P_main_at_inventory=place['P30'][pn-1] if pn else '',source=status,
                 match=int(rec[i]==end),previous=int(rec[i]==expected.get(i-1)),
                 next=int(rec[i]==expected.get(i+1)),reverse=int(rec[i]==expected[362-i]),
                 internal=int(head==tail) if head and tail else '',
                 first_triplet=prior.get(triplet,''))
        prior.setdefault(triplet,i)
        rows.append(row)
        if notes:
            print('list',i,nr or '-',t['unit'],t['gate'],start,end,rec[i],
                  row['internal'] if row['internal']!='' else '-',file=notes)
    write(out/'positions.csv',' '.join(rows[0]),rows)
    for label,z in [('PI',[r for r in rows if r['source']=='PI']),
                    ('gap',[r for r in rows if r['source']!='PI']),
                    ('gap-clear',[r for r in rows if r['source']=='clear'])]:
        print(label,len(z),{k:sum(r[k] for r in z) for k in ('match','previous','next','reverse')})
    print('Summary',Counter(r['internal'] for r in rows),'earlier triplet',sum(bool(r['first_triplet']) for r in rows))
    # Print nonprojected, literal number correspondence in the unadjusted list too.
    print('PI as-is',sum(v==expected[i] for i,v in base.items()),'/',len(base))
    return base,rec,expected,link,table


def formula(w,p,q):
    # Include all headings, even those lacking first mode. Require a local
    # "Say, God [name]" before the first "indeed he was" in that opening.
    stream=[(fold(t),s,k) for s in range(p+1,min(p+12,q))
            for k,t in enumerate(w.get(s,[]),1)][:155]
    seq=[a for a,s,k in stream]
    start=next((j for j in range(min(85,len(seq)-2)) if seq[j:j+2]==['قل','الله']),None)
    if start is None:return 0,'','','',''
    base=seq[start+2]
    found=next((j for j in range(start+3,min(len(seq)-4,start+80))
                if seq[j:j+2]==['انه','كان']),None)
    if found is None:return 1,base,'','',''
    a,section,word=stream[found+4]
    return 2,base,section,word,tuple(seq[found+2:found+5])


def grade(w,out,notes,base,rec,expected,link,table):
    headers=read(UNITS)
    rows=[]
    for j,h in enumerate(headers):
        p=int(h['marker'])
        q=int(headers[j+1]['marker']) if j+1<len(headers) else max(w)+1
        u,g=map(int,re.findall(r'\d+',h['label']))
        i=19*(u-1)+g
        heading=fold(h['label'].partition('باب')[-1])
        flag,opening,s,k,trio=formula(w,p,q)
        t=trio[-1].removesuffix('ا') if trio else ''
        reverse=' '.join(str(n) for n,r in table.items() if opening and fold(r['opening'])==opening)
        row=dict(heading=p,unit=u,gate=g,i=i,seen=flag,begin=s,word=k,
                 printed_vs_invoked=int(heading==opening) if opening and heading else '',
                 summary_vs_invoked=int(fold(table[i]['opening'])==opening) if opening else '',
                 opening_rows=reverse)
        for tag,d in [('as_is',base),('summary',expected),
                      ('gap_only',rec),('indexed',{n:rec[n] for n in link})]:
            for delta,suffix in [(0,''),(-1,'_prior'),(1,'_later')]:
                item=d.get(i+delta)
                row[tag+suffix]=int(t==item) if item and t else ''
        row['third_at']=' '.join(str(n) for n,x in expected.items() if t and t==x)
        row['litany_at']=' '.join(str(n) for n,x in rec.items() if t and t==x)
        row['different']=int(rec[i]!=expected[i])
        rows.append(row)
        if notes:print('gate',i,heading or '-',opening or '-',p,s or '-',k or '-',
                       rec[i],expected[i],*trio,file=notes)
    write(out/'destinations.csv',' '.join(rows[0]),rows)
    print('headings',len(rows),len({r['i'] for r in rows}),'stage',Counter(r['seen'] for r in rows))
    for k in rows[0]:
        if k.startswith(('as_is','summary','gap_only','indexed','printed')):
            print(k,Counter(r[k] for r in rows))
    print('conflicts',Counter((r['gap_only'],r['summary']) for r in rows if r['different']))


def main(raw,out,private=None):
    notes=private.open('w') if private else None
    out.mkdir(exist_ok=True,parents=True)
    w=raw_text(raw,PIN)
    grade(w,out,notes,*crosswalk(w,out,notes))
    if notes:notes.close()


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
