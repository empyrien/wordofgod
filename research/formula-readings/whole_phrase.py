"""Audit one identified Arabic subtraction. Keep the manuscript separate from PI.
python3 -B research/formula-readings/whole_phrase.py RAW QURAN_JSON SIMPLE_CLEAN OUT
Tables contain fixed test words, locations and numbers, no inventory text dumps.
"""
from collections import defaultdict, Counter
import sys
from pathlib import Path
from itertools import product
from numeral_advice import records, alphabet, write
from moon_limits import source, value

KEY='BB00289'
MINUS='اليوم'
Q='مراتب قبل الفجر'.split()
EQUATION='فتفكر في عدة اليوم فانه اذا نقص من مراتب قبل الفجر تبين سر المبدء والماب'.split()
P=EQUATION.index(MINUS)
D=EQUATION.index(Q[0])-P
assert D==5 and EQUATION[P+D:P+D+3]==Q

def v(words):
    return value(''.join(words))

def comparison(j,t,o):
    output=[]
    targets=set()
    for edition,verses in source(j,t).items():
        chapters=defaultdict(int)
        for (s,n),words in verses.items():chapters[s]+=v(words)
        assert len(chapters)==114
        base=v(verses[1,1])
        assert base==786
        assert [s for s,x in chapters.items() if x==1002]==[112]
        for s,total in chapters.items():
            extra=0 if s in (1,9)else base
            output.append([edition,s,total,total+extra])
        assert [v(verses[112,i])for i in range(1,5)]==[220,231,240,311]
        print(edition,'smallest',min(chapters.values()),'distinct',len(set(chapters.values())))
        if edition=='json':targets.update(chapters.values())
    write(o,'whole-chapters','edition sura numbered with_invocation',output)
    rows=[]
    for i,k in enumerate(Q+[MINUS,'ضرب','بسور','الله','رب','طرب','فضرب','من','عدة','تبين'],1):
        rows.append((i,k,'+'.join(str(value(c))for c in k),value(k)))
    write(o,'whole-letters','item expression components abjad',rows)
    assert v(Q)-value(MINUS)==value('ضرب')==1002
    assert value('بسور')==value('الله')+value('رب')==268
    options=[]
    def add(tag,phrase,day=MINUS):
        n=value(phrase.replace(' ',''))
        d=value(day.replace(' ',''))
        options.append([tag,phrase,day,n,d,n-d,int(n-d in targets)])
    for first,last in ((i,j)for i in range(3)for j in range(i+1,4)):
        for day in (MINUS,'يوم','عدة اليوم'):
            add('span',' '.join(Q[first:last]),day)
    for phrase in ('من مراتب قبل الفجر','مراتب قبل الفجر تبين','مراتب قبل الفجر يتبين',
                   'المراتب قبل الفجر','مراتب قبل الفخر','مراتب قبل الهجرتين',
                   'مراتب قبل الجزئين','مراتب قبل الفجرين','مراتب قبل الغيبتين','مراتب قبل الجفرتين',
                   'مراتب قبل فجر'):
        add('alternative',phrase)
    add('no_articles','مراتب قبل فجر','يوم')
    add('sleep','مراتب قبل الفجر','النوم')
    write(o,'whole-options','kind from_phrase less_phrase whole less difference any_numbered_chapter',options)
    return targets

def changes(w,b,attach):
    if not attach:
        return w,list(range(len(w)))
    # Join standalone waw to the next token in the same paragraph only.
    a,idx=[],[]
    start=0
    for stop in b:
        i=start
        while i<stop:
            idx.append(i)
            if w[i]=='و'and i+1<stop:
                a.append(w[i]+w[i+1])
                i+=2
            else:
                a.append(w[i])
                i+=1
        start=stop
    assert start==len(w)
    return a,idx

def offsets(raw,targets,o):
    vals,t=alphabet(raw)
    values=dict(zip(t,vals))
    notes=[]
    total=defaultdict(Counter)
    files=defaultdict(lambda:defaultdict(Counter))
    families=defaultdict(lambda:defaultdict(Counter))
    loose=[]
    def metric(key,pin,f,stat,n):
        if n>0:
            total[key][stat]+=n
            files[key][stat][pin]+=n
            families[key][stat][f]+=n

    for pin,f,l,b,ids in records(raw,('BB','BH')):
        assert (b[-1] if b else 0)==len(ids)
        orig=[t[x]for x in ids]
        # Same exact arithmetic for concatenated waw variants.
        for attach in (0,1):
            w,idx=changes(orig,b,attach)
            n=len(w)
            def val(word):
                if word in values:return values[word]
                assert attach and word.startswith('و') and word[1:]in values
                u=values[word[1:]]
                return -1 if u<0 else u+6
            a=[val(s)for s in w]
            # Retain the letter as its own stratum in addition to the BB pool.
            panels=(pin[:2],)+(('letter',) if pin==KEY else ())
            counts=defaultdict(Counter)
            for j in range(n-2):
                if a[j]<0 or a[j+1]<0 or a[j+2]<0:continue
                y=a[j]+a[j+1]+a[j+2]
                typ=['triple']
                if w[j]=='مراتب':
                    typ.append('maratib')
                    if w[j+1]=='قبل':typ.append('maratib_qabl')
                if j>0 and w[j-1]=='من':typ.append('after_min')
                if w[j+2]=='الفجر':typ.append('to_fajr')
                for tag in typ:
                    row=counts[tag]
                    row['opportunities']+=1
                    if y==1089:row['result']+=1
                    if y-87 in targets:row['any_sura']+=1
                    if y-87==268:row['second']+=1
                if (len(typ)>1 and (y==1089 or 'maratib'in typ or 'to_fajr'in typ)) or (pin==KEY and y==1089):
                    notes.append([attach,pin,f,'+'.join(typ[1:])or'triple',0,idx[j]+1,idx[j+2]+(2 if orig[idx[j+2]]!=w[j+2]else 1),y,87,y-87])
                for gap in (4,5,6):
                    i=j-gap
                    if i<0 or a[i]<0:continue
                    d=y-a[i]
                    tags=['gap'+str(gap)]
                    if gap==D:
                        if w[i]==MINUS:tags.append('day')
                        if w[j]=='مراتب':tags.append('gap5_maratib')
                        if w[j-1]=='من':tags.append('gap5_min')
                        if w[i]==MINUS and w[j-1]=='من':tags.append('day_min')
                        if w[j-2]=='نقص'and w[j-1]=='من':tags.append('nuqisa_min')
                        if w[j-4:j]==['فانه','اذا','نقص','من']:tags.append('frame')
                    for tag in tags:
                        row=counts[tag]
                        row['opportunities']+=1
                        if d==1002:row['result']+=1
                        if d in targets:row['any_sura']+=1
                        if d==268:row['second']+=1
                    if (d==1002 and gap==5) or (pin==KEY and d in targets)or (gap==5 and 'nuqisa_min'in tags):
                        notes.append([attach,pin,f,'+'.join(tags),idx[i]+1,idx[j]+1,idx[j+2]+(2 if orig[idx[j+2]]!=w[j+2]else 1),y,a[i],d])
            for panel in panels:
                for tag,c in counts.items():
                    for stat,m in c.items():metric((attach,panel,tag),pin,f,stat,m)
            if pin!=KEY:continue
            # Full endpoint latitude in this letter. No sign reversals.
            for length in (1,2,3):
                c=Counter()
                for j in range(1,n-length+1):
                    if min(a[j:j+length])<0:continue
                    y=sum(a[j:j+length])
                    for i in range(j):
                        if a[i]<0:continue
                        c['opportunities']+=1
                        d=y-a[i]
                        if d==1002:c['result']+=1
                        if d in targets:c['any_sura']+=1
                        if d==268:c['second']+=1
                        if d==1002:
                            k=j+length-1
                            loose.append((attach,length,idx[i]+1,idx[j]+1,idx[k]+(2 if orig[idx[k]]!=w[k]else 1),a[i],y))
                for stat,m in c.items():metric((attach,'letter','free'+str(length)),pin,f,stat,m)
    stats=[]
    for attach,panel in product((0,1),('letter','BB','BH')):
        for tag in ('triple','after_min','maratib','maratib_qabl','to_fajr','gap4','gap5','gap6','gap5_maratib',
                    'gap5_min','day','day_min','nuqisa_min','frame')+(('free1','free2','free3')if panel=='letter'else ()):
            key=attach,panel,tag
            c=total[key]
            stats.append((attach,panel,tag,c['opportunities'],len(files[key]['opportunities']),len(families[key]['opportunities']),
                          c['result'],len(files[key]['result']),len(families[key]['result']),c['any_sura'],c['second']))
    write(o,'whole-counts','join_waw panel filter opportunities records families hits hit_records hit_families any_sura to_268',stats)
    write(o,'whole-selected','join_waw work family reason earlier start end total less difference',notes)
    write(o,'whole-free','join_waw words earlier start end subtrahend minuend',loose)
    for r in stats:
        if not r[0] and r[3]>0:print(*r[1:])

if __name__=='__main__':
    raw,j,t,out=map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=True)
    offsets(raw,comparison(j,t,out),out)
