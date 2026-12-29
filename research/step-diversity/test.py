"""Describe where the 9,257 numerical paths get their instructions.

Usage: python3 -B test.py RAW OUT

Reads RAW/sites.csv.gz, records.csv, records.tsv, forms-index.tsv, forms.tsv.
No reader judgment is opened. Nothing is excluded by language.
Everything in OUT is free of source text except OUT/private/review.tsv.
See diversity-plan.md for the definitions, which were fixed before any run.
"""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import accumulate
from math import exp,log
from pathlib import Path
from statistics import median
import csv
import gzip
import json
import sys
import unicodedata

CHECK='76441a3ede6681b488d73dc02af6c110590b80ac18dfa44375073dbb4345e479'
SHORT,LONG=12,18    # opening read first, and the length every path had to supply
CONTEXT=12          # words on either side consulted when deciding what a letter is
ORDER=4             # successive letters in alphabetical order
RUN=8               # separate letters looked up in joined writing
GRAM,PLACES=5,10    # stock wording: a five-word string in ten or more paragraphs
COMMON=150          # size of the alternative, frequency-based list
STRIDE=997          # spacing of the ordinary reference windows
AMBIGUOUS,CLEAR=32,8
CLASSES='alphabet spelled letters_other symbol mixed stock particles lexical'.split()
KINDS='LSWIPC'      # letter run, symbol, lone waw, other lone letter, particle, content

CHANGES=str.maketrans({
    'ى':'ي','ی':'ي',                  # yeh
    'ک':'ك',                                    # kaf
    'ة':'ه','ہ':'ه','ھ':'ه','ە':'ه',  # heh
    'ٱ':'ا','ـ':None})                     # wasla, tatweel
WAW='و'
FEH='ف'
ARTICLE='ال'


def fold(s):
    """Base letters only. Used for comparison, never for display or for values."""
    s=unicodedata.normalize('NFKD',s).translate(CHANGES)
    return ''.join(c for c in s if unicodedata.category(c)=='Lo')


ABJAD=fold('ابجدهوزحطيكلمنسعفصقرشتثخذضظغ')
HIJAI=fold('ابتثجحخدذرزسشصضطظعغفقكلمنهوي')
ORDERS=[{c:i for i,c in enumerate(s)} for s in (ABJAD,HIJAI)]

NAMES={}
for _row in '''ا الف|ب با باء|ت تا تاء|ث ثا ثاء|ج جيم|ح حا حاء|خ خا خاء|د دال|ذ ذال
|ر را راء|ز زا زاء زاي|س سين|ش شين|ص صاد|ض ضاد|ط طا طاء|ظ ظا ظاء|ع عين|غ غين
|ف فا فاء|ق قاف|ك كاف|ل لام|م ميم|ن نون|ه ها هاء|و واو|ي يا ياء'''.split('|'):
    _letter,*_names=map(fold,_row.split())
    for _name in _names:
        NAMES[_name]=NAMES[ARTICLE+_name]=_letter

# One list for both languages, applied to every record alike.
PARTICLES={fold(x) for x in '''
في من الى على عن مع عند بين بعد قبل حتى لدى
ان انه انها انهم انك انكم اني انا اننا لان لانه
لا ما لم لن لو لولا ليس غير الا او ام بل ثم قد لقد اذ اذا كما بما مما فيما عما لما
انما كي لكي هو هي هم هما انت انتم نحن اياه اياك
له لها لهم لك لكم لي لنا به بها بهم بك بكم بي بنا فيه فيها فيهم فيك
منه منها منهم منك منكم مني منا عنه عنها عنهم عنك عنا
عليه عليها عليهم عليك عليكم علينا اليه اليها اليهم اليك اليكم الينا
هذا هذه ذلك تلك اولئك هؤلاء الذي التي الذين هنا هناك هنالك يا ايها
از در به با بر را که تا چه چون اگر هم نه این آن او ایشان شما تو هر جز پس برای
است نیست نیز مگر بلکه لیکن لکن اما ها های می چنانچه زیرا
'''.split()}
# Content words that would otherwise look like a joined conjunction and a particle.
KEEP={fold(x) for x in 'ولي وهم فهم فلك واو'.split()}


def closed(x):
    return x in PARTICLES or (x[0] in WAW+FEH and x[1:] in PARTICLES and x not in KEEP)


def ordered(seq):
    """Longest alphabetical stretch, and all places inside a stretch of ORDER or more."""
    best=0
    marked=set()
    for where in ORDERS:
        at=[where.get(x if len(x)==1 else NAMES.get(x)) for x in seq]
        for step in (1,-1):
            run=0
            for j,x in enumerate(at):
                if x is None:
                    run=0
                elif j and at[j-1] is not None and x-at[j-1]==step:
                    run+=1
                else:
                    run=1
                best=max(best,run)
                if run>=ORDER:
                    marked.update(range(j-run+1,j+1))
    return best,marked


def kinds(seq,common):
    """One code from KINDS for each folded word."""
    listed=ordered(seq)[1]
    out=[]
    for j,x in enumerate(seq):
        if not x:
            out.append('S')
        elif j in listed:
            out.append('L')
        elif len(x)==1:
            out.append('W' if x==WAW else 'I')
        else:
            out.append('P' if common(x) else 'C')
    j=0
    while j<len(seq):
        e=j
        while e<len(seq) and len(seq[e])==1:
            e+=1
        # Repeated conjunctions alone never make a run of letters.
        if e-j>=3 and len(set(seq[j:e])-{WAW})>=2:
            out[j:e]=['L']*(e-j)
        j=max(e,j+1)
    return out


def letter_strings(seq,ks):
    for j in range(len(seq)-RUN+1):
        if all(k=='L' and len(x)==1 for x,k in zip(seq[j:j+RUN],ks[j:j+RUN])):
            yield j,''.join(seq[j:j+RUN])


def label(f,n):
    if f['S']:
        return 'symbol'
    if 2*f['L']>=n:
        if f['ordered']>=ORDER:
            return 'alphabet'
        return 'spelled' if 2*f['attested']>=n else 'letters_other'
    if f['L'] or f['I']>=2:
        return 'mixed'
    if 3*f['stock']>=2*n:
        return 'stock'
    if 3*f['content']<n or 3*f['types']<2*n:
        return 'particles'
    return 'lexical'


def profile(w,n,which,stock,attested):
    a=w['at']
    seq=w['letters'][a:a+n]
    ks=w[which][a:a+n]
    count=Counter(ks)
    covered=set()
    for j in range(n-GRAM+1):
        if stock[w['codes'][j:j+GRAM]]>=PLACES:
            covered.update(range(j,j+GRAM))
    joined=set()
    for j,g in letter_strings(seq,ks):
        if attested.get(g):
            joined.update(range(j,j+RUN))
    f={k:count[k] for k in KINDS}
    f.update(types=len(set(seq)),content=len({x for x,k in zip(seq,ks) if k=='C'}),
             ordered=ordered(seq)[0],stock=len(covered),attested=len(joined))
    f['label']=label(f,n)
    return f


def self_check():
    """Invented strings with known answers. A failure here stops the run."""
    assert len(ABJAD)==len(HIJAI)==28 and set(ABJAD)==set(HIJAI)
    assert all(len(x)>1 for x in PARTICLES)
    assert ordered(list(ABJAD[:12]))[0]==12
    assert ordered(list(HIJAI[::-1]))[0]==28
    assert kinds(list(ABJAD[:12]),closed)==['L']*12
    assert kinds([WAW]*4,closed)==['W']*4
    assert kinds([fold(x) for x in 'قال و من و في و لا'.split()],closed)==list('CWPWPWP')
    # heh, waw and yeh are neighbours in the alphabet, but this is ordinary Persian
    assert kinds([fold(x) for x in 'ها و یا'.split()],closed)==list('PWP')


def numbers(s):
    return list(map(int,s.split()))


def digest(kind,s):
    return sha256(f'diversity/v1/{kind}/{s[0]}/{s[1]}'.encode('utf8')).hexdigest()


def table(path,fields,rows,delimiter=','):
    with path.open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fields.split(),delimiter=delimiter,lineterminator='\n',
                         extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def sites(raw):
    p=raw/'sites.csv.gz'
    assert sha256(p.read_bytes()).hexdigest()==CHECK,'sites.csv.gz is not the frozen table'
    with gzip.open(p,'rt',encoding='utf8',newline='') as f:
        rows=[r for r in csv.DictReader(f) if len(r['continuous'].split())>=LONG]
    assert len(rows)==9257 and len({r['id'] for r in rows})==9257
    return rows


def index(raw):
    """Map each id to a folded spelling and to its value. Values are never recomputed."""
    seen={}
    code={}
    value={}
    text=[]
    with (raw/'forms-index.tsv').open(encoding='utf8') as f:
        for s in f:
            if not s.strip():
                continue
            i,n,w=s.rstrip('\n').split('\t')
            x=fold(w)
            if x not in seen:
                seen[x]=len(text)
                text.append(x)
            code[i]=seen[x]
            value[i]=int(n)
    return code,value,text


def records(raw):
    with (raw/'records.tsv').open(encoding='utf8') as f:
        for s in f:
            p=s.split()
            if not p:
                continue
            n=int(p[4])
            ends=[0]+list(map(int,p[5:n+5]))
            ids=p[n+6:]
            assert len(ids)==int(p[n+5])==ends[-1]
            yield p[0],p[1],ends,ids


def window(family,codes,values,i,text):
    lo=max(0,i-CONTEXT)
    return dict(family=family,at=i-lo,codes=tuple(codes[i:i+LONG]),values=tuple(values[i:i+LONG]),
                letters=[text[c] for c in codes[lo:i+LONG+CONTEXT]])


def replay(r,meta):
    """Recompute one address from the cached values, as in screen.py."""
    family,s_ends,v,_=meta[r['source']]
    t_family,ends,w,_=meta[r['target']]
    i=int(r['start'])-1
    j=int(r['paragraph'])
    base=ends[j-1]
    size=ends[j]-base
    room=len(w)-base
    assert family==r['family'] and family!=t_family==r['target']
    assert s_ends[int(r['source_paragraph'])-1]+int(r['word'])-1==i
    assert base==int(r['base']) and size==int(r['size'])
    pos=[]
    total=0
    for x in v[i:i+24]:
        total+=x
        if x<=0 or total>room:
            break
        pos.append(total)
    assert pos==numbers(r['continuous']) and pos[SHORT-1]<=size
    assert list(v[i:i+SHORT])==numbers(r['steps'])[:SHORT]
    return dict(start=(r['source'],i+1),family=family,source_paragraph=int(r['source_paragraph']),
                word=int(r['word']),steps=tuple(v[i:i+SHORT]),near=pos[SHORT-1],far=pos[LONG-1],
                target=r['target'],paragraph=(r['target'],j),size=size,room=room,
                cells=[(r['target'],base+t) for t in pos[:SHORT]])


def written(raw,meta,pins):
    out={p:[None]*len(meta[p][2]) for p in pins}
    with (raw/'forms.tsv').open(encoding='utf8') as f:
        for s in f:
            if s.partition('\t')[0] not in out:
                continue
            pin,para,*w=s.rstrip('\n').split('\t')
            while w and not w[-1]:
                w.pop()
            if not w:
                continue
            a,b=meta[pin][1][int(para)-1:int(para)+1]
            assert len(w)==b-a,'written and normalized paragraphs differ in length'
            out[pin][a:b]=w
    return out


def spread(counts):
    """Concentration of paths over units, and what the unit count alone could rule out."""
    n=sum(counts)
    k=len(counts)
    if not n:
        return dict(units=0,paths=0)
    return dict(units=k,paths=n,largest=max(counts),largest_share=round(max(counts)/n,4),
                inverse_simpson=round(n*n/sum(x*x for x in counts),3),
                exp_entropy=round(exp(-sum(x/n*log(x/n) for x in counts)),3),
                upper95_if_none=round(1-0.05**(1/k),6))


def main(raw,out):
    self_check()
    private=out/'private'
    private.mkdir(parents=True,exist_ok=True)

    # 1. Addresses, replayed against the cache.
    rows=sites(raw)
    panel={}
    lang={}
    with (raw/'records.csv').open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            panel[r['pin']]=r['panel']
            lang[r['pin']]=r['lang']
    code,value,text=index(raw)
    needs={r[k] for r in rows for k in ('source','target')}
    meta={}
    in_records=Counter()
    reference=[]
    seen=0
    for pin,family,ends,ids in records(raw):
        codes=[code[i] for i in ids]
        in_records.update(set(codes))
        if pin not in needs and panel.get(pin) not in ('BH','BB'):
            continue
        values=[value[i] for i in ids]
        if pin in needs:
            meta[pin]=family,ends,tuple(values),codes
        if panel.get(pin) in ('BH','BB'):
            for i in range(-seen%STRIDE,len(ids)-LONG+1,STRIDE):
                w=window(family,codes,values,i,text)
                w['panel']=panel[pin]
                reference.append(w)
            seen+=len(ids)
    assert meta.keys()==needs
    paths=[replay(r,meta) for r in rows]
    starts=defaultdict(list)
    for p in paths:
        starts[p['start']].append(p)
    keys=sorted(starts)
    destinations={(p['size'],p['room'],p['target'],p['paragraph']) for p in paths}
    assert len({p['family'] for p in paths})==47
    assert len({p['target'] for p in paths})==965
    assert len({p['paragraph'] for p in paths})==len(destinations)==4237

    region={}
    last=None
    for s in keys:
        joined=last is not None and last[0]==s[0] and s[1]-last[1]<LONG
        region[s]=region[last] if joined else s
        last=s

    # 2. Words. Two definitions of a particle, one listed and one from frequency.
    ranked=sorted(in_records,key=lambda c:(-in_records[c],text[c]))
    frequent={text[c] for c in ranked[:COMMON] if 2<=len(text[c])<=3}
    windows={}
    for s in keys:
        family,_,values,codes=meta[s[0]]
        windows[s]=window(family,codes,values,s[1]-1,text)
    five=set()
    eight=set()
    for w in list(windows.values())+reference:
        w['listed']=kinds(w['letters'],closed)
        w['frequency']=kinds(w['letters'],frequent.__contains__)
        five.update(w['codes'][j:j+GRAM] for j in range(LONG-GRAM+1))
        a=w['at']
        eight.update(g for _,g in letter_strings(w['letters'][a:a+LONG],w['listed'][a:a+LONG]))

    # 3. One pass for stock wording, joined spellings and all starts that would fit.
    def reach(near,far,family):
        return sum(size>=near and room>=far and target!=family
                   for size,room,target,_ in destinations)

    most=max(d[0] for d in destinations)
    farthest=max(d[1] for d in destinations)
    stock=Counter()
    attested=defaultdict(set)
    fits=set()
    stopped=0
    possible=0
    for pin,family,ends,ids in records(raw):
        codes=[code[i] for i in ids]
        for a,b in zip(ends,ends[1:]):
            part=tuple(codes[a:b])
            stock.update({part[j:j+GRAM] for j in range(len(part)-GRAM+1)}&five)
            if eight:
                words=[text[c] for c in part]
                line=''.join(words)
                found=[k for k in range(len(line)-RUN+1) if line[k:k+RUN] in eight]
                if found:
                    owner=[t for t,w in enumerate(words) for _ in w]
                    for k in found:
                        # joined writing averages at least two letters to a word here
                        if 2*(owner[k+RUN-1]-owner[k]+1)<=RUN:
                            attested[line[k:k+RUN]].add(pin)
        if panel.get(pin) in ('BH','BB'):
            values=[value[i] for i in ids]
            total=[0]+list(accumulate(values))
            for i in range(len(ids)-LONG+1):
                possible+=1
                near=total[i+SHORT]-total[i]
                far=total[i+LONG]-total[i]
                if near<=most and far<=farthest and any(
                        size>=near and room>=far and target!=family
                        for size,room,target,_ in destinations):
                    if min(values[i:i+LONG])>0:
                        fits.add((pin,i+1))
                    else:
                        stopped+=1

    # 4. Classify every start. Nothing is dropped.
    original=written(raw,meta,{s[0] for s in keys})
    info={}
    for s in keys:
        w=windows[s]
        i=s[1]-1
        tokens=original[s[0]][i:i+LONG]
        assert None not in tokens
        a=profile(w,SHORT,'listed',stock,attested)
        b=profile(w,LONG,'listed',stock,attested)
        alt=profile(w,SHORT,'frequency',stock,attested)
        alt_long=profile(w,LONG,'frequency',stock,attested)
        opening=tokens[:SHORT]
        attached=sum(any(unicodedata.category(c)[0] in 'NPS' for c in t) for t in opening)
        bare=sum(not fold(t) for t in opening)
        reasons=[]
        if a['label'] in ('mixed','letters_other','symbol'):
            reasons.append('composition')
        if a['label']!=b['label']:
            reasons.append('window')
        if a['label']!=alt['label']:
            reasons.append('particle_list')
        if a['label'] in ('particles','lexical') and (a['content'] in (3,4) or a['types'] in (7,8)):
            reasons.append('threshold')
        if a['label'] in ('stock','particles','lexical') and a['stock'] in (7,8):
            reasons.append('stock_threshold')
        if a['label']=='alphabet' and a['ordered']<SHORT//2:
            reasons.append('short_order')
        if attached or bare:
            reasons.append('symbols')
        own=any(s[0] in attested.get(g,()) for _,g in letter_strings(
            w['letters'][w['at']:w['at']+SHORT],w['listed'][w['at']:w['at']+SHORT]))
        ks=w['listed'][w['at']:w['at']+SHORT]
        distance={k:sum(x for x,y in zip(w['values'],ks) if y==k) for k in KINDS}
        info[s]=dict(short=a,long=b,alt=alt,alt_long=alt_long,reasons=reasons,attached=attached,
                     bare=bare,own=own,distance=distance)

    # 5. Coverage by class and the marginal contribution of each start.
    shown=[]
    for n,which in ((SHORT,'short'),(LONG,'long')):
        users=defaultdict(set)
        for p in paths:
            for cell in p['cells']:
                users[cell].add(info[p['start']][which]['label'])
        alone=Counter(next(iter(x)) for x in users.values() if len(x)==1)
        for name in CLASSES:
            ss=[s for s in keys if info[s][which]['label']==name]
            ps=[p for s in ss for p in starts[s]]
            shown.append(dict(instruction_words=n,kind=name,starts=len(ss),
                step_sequences=len({p['steps'] for p in ps}),regions=len({region[s] for s in ss}),
                families=len({p['family'] for p in ps}),paths=len(ps),
                paragraphs=len({p['paragraph'] for p in ps}),
                words_reached=len({c for p in ps for c in p['cells']}),words_only_here=alone[name],
                effective_starts=spread([len(starts[s]) for s in ss]).get('inverse_simpson',0)))
    table(out/'classes.csv','instruction_words kind starts step_sequences regions families paths '
          'paragraphs words_reached words_only_here effective_starts',shown)

    review=choose(keys,starts,region,info)
    lines=[]
    got_paragraphs=set()
    got_cells=set()
    mismatched=0
    for s in sorted(keys,key=lambda s:(-len(starts[s]),s)):
        ps=starts[s]
        p=ps[0]
        d=info[s]
        a=d['short']
        paragraphs={x['paragraph'] for x in ps}
        cells={c for x in ps for c in x['cells']}
        predicted=reach(p['near'],p['far'],p['family'])
        mismatched+=predicted!=len(ps)
        lines.append(dict(source=s[0],start=s[1],source_paragraph=p['source_paragraph'],
            word=p['word'],family=p['family'],panel=panel[s[0]],lang=lang[s[0]],
            region_start=region[s][1],sum12=p['near'],sum18=p['far'],paths=len(ps),
            predicted_paths=predicted,new_paragraphs=len(paragraphs-got_paragraphs),
            new_words=len(cells-got_cells),kind12=a['label'],kind18=d['long']['label'],
            kind12_frequency_list=d['alt']['label'],letters=a['L'],lone_waw=a['W'],
            lone_letters=a['I'],particles=a['P'],content=a['C'],word_types=a['types'],
            content_types=a['content'],content_types_frequency_list=d['alt']['content'],
            alphabetical_stretch=a['ordered'],letters_attested_joined=a['attested'],
            joined_in_same_record=int(d['own']),stock_words=a['stock'],
            distinct_steps=len(set(p['steps'])),
            content_share_of_distance=round(d['distance']['C']/p['near'],4),
            attached_symbols=d['attached'],bare_symbols=d['bare'],
            crosses_source_paragraph=int(s[1]-1+SHORT>meta[s[0]][1][p['source_paragraph']]),
            ambiguous=' '.join(d['reasons']),review=review.get(s,'')))
        got_paragraphs|=paragraphs
        got_cells|=cells
    table(out/'starts.csv',' '.join(lines[0]),lines)

    # 6. The lexical threshold is a choice, so show every value of it.
    curve=[]
    for n,pairs in ((SHORT,(('listed','short'),('frequency','alt'))),
                    (LONG,(('listed','long'),('frequency','alt_long')))):
        for name,which in pairs:
            words=[s for s in keys if not info[s][which]['S'] and not info[s][which]['L']
                   and info[s][which]['I']<2]
            for k in range(n+1):
                ss=[s for s in words if info[s][which]['content']>=k]
                curve.append(dict(instruction_words=n,particle_list=name,min_content_types=k,
                    starts=len(ss),not_stock=sum(3*info[s][which]['stock']<2*n for s in ss),
                    regions=len({region[s] for s in ss}),families=len({s_family(starts,s) for s in ss}),
                    paths=sum(len(starts[s]) for s in ss)))
    table(out/'lexical-curve.csv','instruction_words particle_list min_content_types starts '
          'not_stock regions families paths',curve)

    # 7. The same classifier on ordinary, evenly spaced windows.
    groups=defaultdict(list)
    for w in reference:
        near=sum(w['values'][:SHORT])
        fit=min(w['values'][:SHORT])>0 and near<=most
        groups[w['panel'],profile(w,SHORT,'listed',stock,attested)['label']].append((near,fit))
    sizes=Counter(w['panel'] for w in reference)
    table(out/'reference.csv','panel kind windows share median_sum12 fit_largest_paragraph',
          [dict(panel=a,kind=b,windows=len(groups[a,b]),share=round(len(groups[a,b])/sizes[a],4),
                median_sum12=median(x for x,_ in groups[a,b]) if groups[a,b] else '',
                fit_largest_paragraph=sum(y for _,y in groups[a,b]))
           for a in sorted(sizes) for b in CLASSES])

    # 8. What a more even deck would look like.
    caps=[]
    for cap in (1,2,5,10,25,50,100,None):
        x=spread([len(ps) if cap is None else min(cap,len(ps)) for ps in starts.values()])
        caps.append(dict(x,cap=cap or 'none'))
    table(out/'caps.csv','cap paths units largest_share inverse_simpson exp_entropy',caps)

    # 9. Summary.
    levels=dict(start=lambda p:p['start'],step_sequence=lambda p:p['steps'],
                region=lambda p:region[p['start']],source_record=lambda p:p['start'][0],
                source_family=lambda p:p['family'],destination=lambda p:p['target'],
                paragraph=lambda p:p['paragraph'])
    lexical=[p for p in paths if info[p['start']]['short']['label']=='lexical']

    def share(omit):
        kept=[s for s in keys if s_family(starts,s) not in omit]
        good=[s for s in kept if info[s]['short']['label']=='lexical']
        n=sum(len(starts[s]) for s in kept)
        return dict(starts=len(kept),lexical_starts=len(good),paths=n,
                    lexical_paths=sum(len(starts[s]) for s in good),
                    lexical_share_of_starts=round(len(good)/len(kept),4) if kept else None,
                    lexical_share_of_paths=round(sum(len(starts[s]) for s in good)/n,4) if n else None)

    by_family=Counter(p['family'] for p in paths)
    top=[f for f,_ in by_family.most_common(2)]
    each=[share({f}) for f in by_family]
    ranges={k:[min(x[k] for x in each),max(x[k] for x in each)]
            for k in ('lexical_share_of_starts','lexical_share_of_paths')}
    by_steps=defaultdict(set)
    amount=Counter()
    for p in paths:
        by_steps[p['steps']].add(p['paragraph'])
        amount[p['steps']]+=1
    widest=amount.most_common(1)[0][0]
    word_use={}
    for k in KINDS:
        word_use[k]=dict(
            each_start_once=sum(info[s]['short'][k] for s in keys),
            each_path_once=sum(info[s]['short'][k]*len(starts[s]) for s in keys),
            distance_each_start_once=sum(info[s]['distance'][k] for s in keys))
    cells=Counter(c for p in paths for c in p['cells'])
    absent=fits-set(starts)
    result=dict(
        checks=dict(paths_replayed=len(paths),starts_with_unexpected_path_count=mismatched,
            step_sequences_expected_from_groups_json=161,step_sequences_found=len(amount),
            table_starts_not_found_by_arithmetic=len(set(starts)-fits)),
        answer=dict(all_starts=len(keys),
            lexical_starts=sum(info[s]['short']['label']=='lexical' for s in keys),
            lexical_starts_18=sum(info[s]['long']['label']=='lexical' for s in keys),
            lexical_starts_frequency_list=sum(info[s]['alt']['label']=='lexical' for s in keys),
            lexical_under_all_three=sum(all(info[s][x]['label']=='lexical'
                                            for x in ('short','long','alt')) for s in keys)),
        spread={k:spread(list(Counter(map(f,paths)).values())) for k,f in levels.items()},
        spread_lexical={k:spread(list(Counter(map(f,lexical)).values())) for k,f in levels.items()},
        omit=dict(none=share(set()),largest_family=dict(share({top[0]}),omitted=top[:1]),
                  largest_two=dict(share(set(top)),omitted=top),leave_one_family_out=ranges),
        coverage=dict(slots=len(paths)*SHORT,distinct_words=len(cells),
            words_selected_once=sum(x==1 for x in cells.values()),most_reused_word=max(cells.values()),
            widest_sequence_paths=amount[widest],widest_sequence_paragraphs=len(by_steps[widest]),
            paragraphs_missed_by_widest_sequence=4237-len(by_steps[widest])),
        funnel=dict(possible_starts_BH_BB=possible,largest_destination_paragraph=most,
            fit_by_arithmetic=len(fits),fit_but_absent_from_table=len(absent),
            absent_records=len({x[0] for x in absent}),
            short_enough_but_stopped_by_zero_value=stopped),
        instruction_words=word_use,
        reference_windows=len(reference),
        ambiguous=dict(starts=sum(bool(info[s]['reasons']) for s in keys),
            reasons=dict(Counter(x for s in keys for x in info[s]['reasons'])),
            shown=sum(x=='ambiguous' for x in review.values()),
            clear_cases_shown=sum(x=='clear' for x in review.values())))
    with (out/'results.json').open('x',encoding='utf8') as f:
        f.write(json.dumps(result,indent=2,sort_keys=True)+'\n')

    # 10. The only file containing source words. It does not show the assigned kind.
    items=[]
    for n,s in enumerate(sorted(review,key=lambda s:digest('show',s)),1):
        p=starts[s][0]
        i=s[1]-1
        line=original[s[0]]
        items.append(dict(item=n,source=s[0],start=s[1],source_paragraph=p['source_paragraph'],
            word=p['word'],before=' '.join(x or '' for x in line[max(0,i-4):i]),
            opening=' '.join(line[i:i+SHORT]),next_six=' '.join(line[i+SHORT:i+LONG]),
            reviewer_kind='',reviewer_note=''))
    secret=private/'review.tsv'
    table(secret,'item source start source_paragraph word before opening next_six '
          'reviewer_kind reviewer_note',items,'\t')
    secret.chmod(0o600)
    print(json.dumps(dict(result['checks'],**result['answer']),indent=2,sort_keys=True))


def s_family(starts,s):
    return starts[s][0]['family']


def choose(keys,starts,region,info):
    """Pick review cases by digest, one per step sequence, spreading over regions first."""
    out={}
    for name,limit in (('ambiguous',AMBIGUOUS),('clear',CLEAR)):
        pool=[s for s in keys if bool(info[s]['reasons'])==(name=='ambiguous')]
        pool.sort(key=lambda s:digest('choose',s))
        single={}
        for s in pool:
            single.setdefault(starts[s][0]['steps'],s)
        rank=Counter()
        queue=[]
        for s in single.values():
            rank[region[s]]+=1
            queue.append((rank[region[s]],digest('choose',s),s))
        out.update((s,name) for _,_,s in sorted(queue)[:limit])
    return out


if __name__=='__main__':
    if len(sys.argv)!=3:
        sys.exit('usage: python3 -B test.py RAW OUT')
    main(Path(sys.argv[1]),Path(sys.argv[2]))
