"""Independent replay with no shared numeration code.
python3 -B research/formula-readings/check_whole.py RAW QURAN_JSON SIMPLE_CLEAN TABLES
"""
import csv, json, re
from collections import Counter, defaultdict
from pathlib import Path

import sys
W,j,t,P=map(Path,sys.argv[1:])
A=dict(zip('ابجدهوزحطيكلمنسعفصقرشتثخذضظغ', [*range(1,10),*range(10,100,10),*range(100,1001,100)]))
Q=dict(A, **dict(zip('ىئؤءأإآةٱ',[10,10,6,1,1,1,1,5,1])))
F=dict(A, **dict(zip('ءةپچژگؤئٴ',[1,5,2,3,7,20,6,10,1])))
def score(s,table):
    return sum(table[c] for c in s if c in table)
def sums(verses):
    c=Counter()
    for (sid,num),verse in verses.items():
        c[sid]+=score(verse,Q)
    return c
def compare(file, rows):
    old=list(csv.reader((P/file).open()))[1:]
    new=[list(map(str,row)) for row in rows]
    assert old==new, (file, [(i,x,y) for i,(x,y) in enumerate(zip(old,new)) if x!=y][:8],len(old),len(new))
    print(file,len(new),'exact match')
J={(s['id'],v['id']): v['text'] for s in json.loads(j.read_text()) for v in s['verses']}
T={}
for line in t.read_text().splitlines():
    if re.match(r'^\d+\|',line):
        s,v,phrase=line.split('|')
        key=(int(s),int(v))
        if key[1]==1 and key[0] not in (1,9):
            phrase=phrase.removeprefix('بسم الله الرحمن الرحيم ')
            assert not phrase.startswith('بسم الله الرحمن الرحيم')
        T[key]=phrase
assert set(J)==set(T) and len(J)==6236
assert score(J[1,1],Q)==score(T[1,1],Q)==786
rows=[]; targets={}
for name,vs in [('json',J),('simple',T)]:
    c=sums(vs)
    targets[name]=set(c.values())
    for n in range(1,115):
        value=c[n]
        rows.append((name,n,value,value+(786 if n not in (1,9) else 0)))
    print(name,'minimum/distinct',min(c.values()),len(targets[name]),'112 verse values',[score(vs[112,n],Q) for n in range(1,5)],'1002 chapters',[n for n,v in c.items() if v==1002])
compare('whole-chapters.csv',rows)
print('Chapters differing by source:',sum(rows[i][2]!=rows[i+114][2] for i in range(114)))
target=targets['json']
with (P/'whole-options.csv').open() as f:
    for row in csv.DictReader(f):
        a,b=(score(row[key],Q) for key in ('from_phrase','less_phrase'))
        assert [a,b,a-b,int(a-b in target)]==[int(row[k]) for k in ('whole','less','difference','any_numbered_chapter')]
        if a-b==1002:print('successful option',row['kind'],row['from_phrase'],row['less_phrase'])
with (P/'whole-letters.csv').open() as f:
    for r in csv.DictReader(f):
        w=r['expression']
        assert '+'.join(str(Q[c]) for c in w)==r['components'] and score(w,Q)==int(r['abjad'])
print('all letter and option rows exact')
words={}; vals={}
for line in (W/'forms-index.tsv').open():
    key,value,word=line.rstrip('\n').split('\t')
    key=int(key); words[key]=word
    value2=score(word,F) if all(c in F for c in word) else -1
    assert value2==int(value)
    vals[key]=value2
print('verified inventory values',len(vals))
records=defaultdict(lambda:[Counter(),defaultdict(set),defaultdict(set)])
def add(panel,joined,stat,record,family,counts):
    c,rr,ff=records[joined,panel,stat]
    c.update(counts)
    for kind,quantity in counts.items():
        if quantity:
            rr[kind].add(record);ff[kind].add(family)
def result(c,d):
    c[0]+=1
    c[1]+=d==1002
    c[2]+=d in target
    c[3]+=d==268
keys=['triple','after_min','maratib','maratib_qabl','to_fajr','gap4','gap5','gap6','gap5_maratib','gap5_min','day','day_min','nuqisa_min','frame']
for line in (W/'records.tsv').open():
    if line[:2] not in ('BB','BH'):continue
    ref,family,lang,split,n,*data=line.split()
    n=int(n)
    breaks=list(map(int,data[:n]))
    seq=list(map(int,data[n+1:]))
    assert len(seq)==int(data[n])
    assert not seq or breaks[-1]==len(seq)
    raw=[(words[i],vals[i]) for i in seq]
    panels=[ref[:2]]+(['letter'] if ref=='BB00289' else [])
    for joined in (0,1):
        if not joined:
            series=raw
        else:
            series=[]
            for first,last in zip([0]+breaks,breaks):
                skip=False
                for i in range(first,last):
                    if skip:skip=False;continue
                    w,v=raw[i]
                    if w=='و' and i+1<last:
                        w2,v2=raw[i+1]
                        series.append((w+w2,6+v2 if v2>=0 else -1));skip=True
                    else:series.append((w,v))
        w=[x[0] for x in series];v=[x[1] for x in series]
        stats=defaultdict(Counter)
        for k in range(2,len(v)):
            j=k-2
            if min(v[j:k+1])<0:continue
            s=v[j]+v[j+1]+v[k]
            found=['triple']
            first=w[j]=='مراتب'
            pre=j>0 and w[j-1]=='من'
            if pre:found.append('after_min')
            if first:
                found.append('maratib')
                if w[j+1]=='قبل':found.append('maratib_qabl')
            if w[k]=='الفجر':found.append('to_fajr')
            for tag in found:result(stats[tag],s-87)
            for gap in (4,5,6):
                i=j-gap
                if i<0 or v[i]<0:continue
                found=['gap'+str(gap)]
                if gap==5:
                    day=w[i]=='اليوم'
                    if first:found.append('gap5_maratib')
                    if pre:found.append('gap5_min')
                    if day:found.append('day')
                    if day and pre:found.append('day_min')
                    if w[j-2:j]==['نقص','من']:found.append('nuqisa_min')
                    if w[j-4:j]==['فانه','اذا','نقص','من']:found.append('frame')
                for tag in found:result(stats[tag],s-v[i])
        if 'letter' in panels:
            for width in (1,2,3):
                tag='free'+str(width)
                for j in range(1,len(v)-width+1):
                    if min(v[j:j+width])<0:continue
                    s=sum(v[j:j+width])
                    for earlier in v[:j]:
                        if earlier>=0:result(stats[tag],s-earlier)
        for panel in panels:
            for tag,count in stats.items():add(panel,joined,tag,ref,family,count)
rows=[]
for joined in (0,1):
    for panel in ('letter','BB','BH'):
        for tag in keys+(['free1','free2','free3'] if panel=='letter' else []):
            c,rr,ff=records[joined,panel,tag]
            rows.append((joined,panel,tag,c[0],len(rr[0]),len(ff[0]),c[1],len(rr[1]),len(ff[1]),c[2],c[3]))
compare('whole-counts.csv',rows)


# Separate sensitivity check with no crossing paragraph breaks.
w=W
word={}
for line in (w/'forms-index.tsv').open():
    key,value,form=line.rstrip('\n').split('\t')
    word[int(key)]=(form,int(value))
line=next(line for line in (w/'records.tsv').open() if line.startswith('BB00289 '))
ref,family,lang,split,n,*data=line.split(); n=int(n)
breaks=list(map(int,data[:n]))
seq=[word[int(i)] for i in data[n+1:]]
print('Inventory letter',len(seq),'tokens',len(breaks),'paragraphs')
for joined in (False, True):
    total=Counter(); hit=Counter()
    for a,b in zip([0]+breaks,breaks):
        words=seq[a:b]
        if joined:
            merged=[]
            i=0
            while i<len(words):
                text,val=words[i]
                if text=='و' and i+1<len(words):
                    next_text,next_val=words[i+1]
                    merged.append((text+next_text,6+next_val if next_val>=0 else -1))
                    i+=2
                else:
                    merged.append((text,val))
                    i+=1
            words=merged
        for i in range(len(words)-2):
            v=[value for text,value in words[i:i+3]]
            if min(v)<0:continue
            total['triple']+=1;hit['triple']+=sum(v)==1089
            for gap in (4,5,6):
                j=i-gap
                if j<0 or words[j][1]<0:continue
                total[gap]+=1;hit[gap]+=sum(v)-words[j][1]==1002
    print(joined,'within-paragraph opportunities',total,'hits',hit)
