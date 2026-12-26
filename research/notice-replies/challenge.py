"""Distance and open-set reading controls. See challenge.md.
python3 -B challenge.py prepare RAW LOCAL
python3 -B challenge.py cards RAW LOCAL
python3 -B challenge.py score RAW RECORDED OUT
"""
import csv,json
from collections import Counter
from pathlib import Path
from fractions import Fraction
from random import Random
import sys
from reading import HERE,sha,inputs,restore,match,schedule,detail,U
from examples import read

def state(raw,data):
    seed=(data/'challenge.txt').read_text().strip()
    assert sha(seed)==(HERE/'challenge.sha256').read_text().strip()
    cases=restore(inputs(raw),HERE/'judgments/masks.csv')
    return cases,seed


def controls(cases):
    def indicator(w):
        return sum(any(c in U.letters(t) for c in 'پچژگ') or U.letters(t).startswith('مي') for t in w)
    def jaccard(x,y):
        a,b=({U.letters(t) for t in w if t!='□' and U.letters(t)} for w in [x,y])
        return Fraction(len(a&b),len(a|b) or 1)
    result=[]
    for i,(x,y) in enumerate(match(cases),1):
        a,b=cases[x]
        c,d=cases[y]
        scores=[]
        for test in (lambda u,v:-abs(u.count('□')-v.count('□')),
                     lambda u,v:-abs(indicator(u)-indicator(v)),jaccard):
            z=test(a,b)+test(c,d)-test(a,d)-test(c,b)
            scores.append(1 if z>0 else 0 if z<0 else .5)
        result.append([i,*scores,int(a.count('□')==b.count('□'))+int(c.count('□')==d.count('□'))])
    return result


def distant(cases,seed,judge):
    result=[]
    for t,p,left,right in schedule(cases,seed,judge):
        result.append('Trial '+str(t))
        for id,k,j in zip('12XY',left+right,[0,0,1,1]):
            w=cases[k][j]
            snippet=w[:36] if j==0 else w[-36:]
            result.append(id+'  '+' '.join(v for v in snippet if v!='□'))
        result.append('')
    return '\n'.join(result)+'\n'


def decoys(raw,seed):
    rec,pages,words=read(raw)
    rows=[r for r in csv.DictReader((HERE/'cases/inclusions.csv').open()) if r['decision']=='kept']
    universe=[r for r in rows if r['panel']=='extension']
    locked={rec[r[k]]['family'] for r in universe for k in ('report','block')}
    original=[''.join(words[r['block']]) for r in universe]
    previous=sorted(r['block'] for r in rows if r['panel']=='benchmark')
    assert len(previous)==29
    Random(sha('substitutes|'+seed)).shuffle(previous)
    chosen={}
    for p in previous:
        if rec[p]['family'] in locked:continue
        t=''.join(words[p])
        if any((len(t)*100>=88*len(s) and U.least(s,t)[0]*100<=12*len(s)) or
               (len(s)*100>=88*len(t) and U.least(t,s)[0]*100<=12*len(t)) for s in original):continue
        code=sha('substitute|'+p)[:8]
        chosen[code]=p
        if len(chosen)==10:break
    assert len(chosen)==10
    docs={p:[] for p in chosen.values()}
    for line in (raw/'forms.tsv').open():
        if line.partition('\t')[0] in docs:
            p,n,*ws=line.split()
            docs[p]+=ws
    return {code:(p,docs[p][:60]) for code,p in chosen.items()}


def prepare(raw,data):
    cases,seed=state(raw,data)
    for reader in 'CD':
        with (data/(reader+'.txt')).open('x') as f:f.write(distant(cases,seed,reader))
    with (data/'names.txt').open('x') as f:
        for code,(p,w) in decoys(raw,seed).items():
            print(code,file=f)
            for i in range(0,60,10):print('  '.join(str(j+1)+'='+v for j,v in enumerate(w[i:i+10],i)),file=f)
            print(file=f)


def bank(cases,seed,additional,reader):
    missing=set(Random(sha('absent|'+seed)).sample(sorted(cases),10))
    prompts=sorted(cases)
    choices=sorted((set(cases)-missing)|set(additional))
    assert len(prompts)==len(choices)==40
    rng=Random(sha('library|'+seed+'|'+reader))
    rng.shuffle(prompts)
    rng.shuffle(choices)
    source={k:v[1] for k,v in cases.items()}
    source.update(additional)
    def strip(a):return ' '.join(t for t in a if t!='□')
    lines=['Possible continuations']+['Y%02d  '%i+strip(source[k]) for i,k in enumerate(choices,1)]
    lines+=['Introductions']+['Q%02d  '%i+strip(cases[k][0]) for i,k in enumerate(prompts,1)]
    return prompts,choices,'\n'.join(lines)+'\n'


def replacements(raw,data,seed):
    masks=json.loads((data/'names.json').read_text())
    items=decoys(raw,seed)
    assert masks.keys()==items.keys()
    assert all(a==sorted(set(a)) and all(1<=i<=60 for i in a) for a in masks.values())
    return {k:[t if i not in masks[k] else '□' for i,t in enumerate(w,1)] for k,(p,w) in items.items()}


def cards(raw,data):
    cases,seed=state(raw,data)
    plus=replacements(raw,data,seed)
    for j in 'EF':
        with (data/(j+'.txt')).open('x') as f:f.write(bank(cases,seed,plus,j)[2])


def permutation(guesses,expected,reader):
    rng=Random('noticeBank26'+reader)
    positions=[(g-1,t) for g,t in zip(guesses,expected) if t]
    assert len(positions)==30
    hits=sum(g+1==t for g,t in positions)
    freq=0
    labels=list(range(1,41))
    for _ in range(99999):
        rng.shuffle(labels)
        freq+=sum(labels[g]==t for g,t in positions)>=hits
    return dict(correct_first=hits,at_least_as_high=freq,p=(freq+1)/100000)


def load(data,j,n):
    with (data/(j+'.csv')).open() as f: rows=list(csv.DictReader(f))
    assert len(rows)==n and all(int(r['trial'])==i and r['confidence'] in ['low','medium','high']
            and r['reason'] and None not in r and r['name'] in ('0','1') for i,r in enumerate(rows,1))
    return rows


def tally(records):
    total=len(records)
    present=sum(r['offered'] for r in records)
    right=sum(r['correct'] for r in records)
    positives=[r for r in records if r['accept']]
    correct=sum(r['correct'] for r in positives)
    wrong=len(positives)-correct
    absent=sum(not r['offered'] for r in positives)
    return dict(n=total,available=present,correct_first=right,accepted_correct=correct,
                accepted_wrong=wrong,false_if_absent=absent,absent=total-present,
                precision=round(correct/len(positives),6) if positives else None)


def save(out,name,records):
    U.write(out,name,' '.join(records[0]),[list(r.values()) for r in records])


def score(raw,data,out):
    cases,seed=state(raw,data)
    out.mkdir()
    ctrl=controls(cases)
    U.write(out,'cues.csv','pair mask script common_types matching_counts',ctrl)
    stats={'simple_totals':dict(zip(['masks','script','common_types','matching_counts'],
                                  map(sum,list(zip(*ctrl))[1:])))}
    catalog={sha('panel26|'+r['report']+'|'+r['block']+'|'+r['start']):r
             for r in csv.DictReader((HERE/'cases/inclusions.csv').open())
             if r['panel']=='extension' and r['decision']=='kept'}
    assert catalog.keys()==cases.keys()
    pairs=match(cases)
    U.write(out,'pair_key.csv','pair report1 block1 report2 block2',
            [[i]+[catalog[k][v] for k in pair for v in ('report','block')]
             for i,pair in enumerate(pairs,1)])
    gaps=[]
    flagged=set()
    for j in 'CD':
        grades=load(data,j,20)
        for r,(n,p,a,b) in zip(grades,schedule(cases,seed,j)):
            assert r['choice'] in ('C','D')
            expect='D' if a==b else 'C'
            correct=int(expect==r['choice'])
            if int(r['name']):flagged.add(p)
            gaps.append([j,n,p,expect,r['choice'],correct,r['confidence'],r['name']])
    for j in 'CD':
        rows=[r for r in gaps if r[0]==j]
        stats[j]=dict(all=detail([r[5] for r in rows]),
                      no_flags=detail([r[5] for r in rows if r[2] not in flagged]),
                      packet_sha256=sha(distant(cases,seed,j)))
    U.write(out,'gaps.csv','judge trial pair key choice correct confidence name',gaps)
    stats['possible_names']=sorted(flagged)
    plus=replacements(raw,data,seed)
    standins=decoys(raw,seed)
    U.write(out,'decoys.csv','code record',[(k,p) for k,(p,w) in standins.items()])
    readers={}
    decisions=[]
    names=set()
    options=[]
    def record(x):return catalog[x]['block'] if x in cases else standins[x][0]
    def six(w):
        v=[U.letters(t) for t in w if t!='□']
        return {tuple(v[i:i+6]) for i in range(len(v)-5) if all(v[i:i+6])}
    for j in 'EF':
        prompts,choices,card=bank(cases,seed,plus,j)
        offers={k:six(cases[k][1] if k in cases else plus[k]) for k in choices}
        options.extend([[j,i,record(k),int(k in plus)] for i,k in enumerate(choices,1)])
        rows=load(data,j,40)
        expected=[choices.index(k)+1 if k in choices else 0 for k in prompts]
        guesses=[int(r['choice']) for r in rows]
        assert all(1<=x<=40 for x in guesses) and all(r['accept'] in ('0','1') for r in rows)
        readers[j]={}
        for k,r,want,g in zip(prompts,rows,expected,guesses):
            if int(r['name']):names.add(k)
            picked=choices[g-1]
            context=six(cases[k][0])
            info=dict(judge=j,trial=r['trial'],report=catalog[k]['report'],block=record(k),
                      offered=int(bool(want)),key=want,choice=g,picked=record(picked),
                      correct=int(want==g),accept=int(r['accept']),confidence=r['confidence'],
                      name=int(r['name']),common_six=sum(bool(context&v) for v in offers.values()))
            readers[j][k]=info
            decisions.append(info)
        counts=tally(readers[j].values())
        perm=permutation(guesses,expected,j)
        assert perm['correct_first']==counts['correct_first'] and counts['absent']==10
        passed=(counts['correct_first']>=6 and counts['accepted_correct']>=5 and
                counts['precision']>=.8 and counts['false_if_absent']<=1)
        stats[j]=dict(all=counts,threshold=passed,shuffle=perm,packet_sha256=sha(card))
    for j in 'EF':
        stats[j]['no_flags']=tally([r for k,r in readers[j].items() if k not in names])
    U.write(out,'options.csv','judge option block substitute',options)
    save(out,'bank.csv',decisions)
    both=Counter()
    joint=[]
    for k in sorted(cases,key=lambda k:catalog[k]['report']):
        r,s=[readers[j][k] for j in 'EF']
        assert r['offered']==s['offered'] and r['common_six']==s['common_six']
        same=int(r['picked']==s['picked'])
        accept=int(r['accept'] and s['accept'])
        both['same_choice']+=same
        both['same_right']+=same*r['correct']
        both['same_wrong']+=same*(1-r['correct'])
        both['both_accept']+=accept
        both['jointly_accepted_right']+=accept*same*r['correct']
        both['jointly_accepted_same_wrong']+=accept*same*(1-r['correct'])
        both['common_six_pairs']+=r['common_six']
        joint.append([r['report'],r['block'],r['offered'],r['picked'],r['accept'],s['picked'],s['accept'],
                      same,accept,int(k in names),r['common_six']])
    U.write(out,'joint.csv','report block offered E E_accept F F_accept same both_accept any_flag common_six',joint)
    stats['agreement']=dict(both)
    stats['both_pass']=all(stats[j]['threshold'] for j in 'EF')
    stats['both_beat_shuffle']=all(stats[j]['shuffle']['p']<.01 for j in 'EF')
    (out/'summary.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)


if __name__=='__main__':
    if not __debug__:raise ValueError('Run without -O')
    fn={'prepare':prepare,'cards':cards,'score':score}[sys.argv[1]]
    fn(*(Path(p) for p in sys.argv[2:]))
