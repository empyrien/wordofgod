"""Prepare and evaluate the twenty anonymized reading pairs. See reading-plan.md.
Only the seed, source hashes, mask indices, assignments and aggregate counts may be shared.
"""
import csv
from collections import defaultdict
from math import comb
from pathlib import Path
from fractions import Fraction
from random import Random
import hashlib,json,sys
from examples import HERE,U


def sha(text):return hashlib.sha256(text.encode()).hexdigest()


def inputs(raw):
    trials=[r for r in csv.DictReader((HERE/'cases/inclusions.csv').open())
            if r['panel']=='extension' and r['decision']=='kept']
    assert len(trials)==40
    need={r[k] for r in trials for k in ['block','report']}
    allwords=defaultdict(list)
    for line in (raw/'forms.tsv').open():
        if line.partition('\t')[0] not in need:continue
        p,n,*w=line.split()
        allwords[p].extend(w)
    result={}
    for r in trials:
        a=int(r['left'])
        h,p=r['report'],r['block']
        key=sha('panel26|'+h+'|'+p+'|'+r['start'])
        result[key]=[allwords[h][a-60:a],allwords[p][:60]]
    assert len(result)==40 and all(len(w)==60 for z in result.values() for w in z)
    return result


def label(key,j):
    return sha('mask26|'+str(j)+'|'+key)[:8]


def phrases(examples):
    rows={label(k,j):(k,j,v[j]) for k,v in examples.items() for j in [0,1]}
    assert len(rows)==80
    return dict(sorted(rows.items()))


def blind_files(raw,directory):
    examples=inputs(raw)
    rows=phrases(examples)
    directory.mkdir()
    for j in range(2):
        with (directory/('fragments'+str(j)+'.txt')).open('x') as f:
            for code,(k,i,w) in rows.items():
                if j!=i:continue
                print(code,file=f)
                for lo in range(0,60,10):
                    print('  '.join(str(n+1)+'='+s for n,s in enumerate(w[lo:lo+10],lo)),file=f)
                print(file=f)
    import secrets
    seed=secrets.token_hex(32)
    (directory/'seed.txt').write_text(seed+'\n')
    (directory/'seed.sha256').write_text(sha(seed)+'\n')
    print('Commitment',sha(seed))


def restore(examples,maskfile):
    rows=phrases(examples)
    masks={}
    with maskfile.open() as f:
        for r in csv.DictReader(f):
            code=r['code']
            assert code not in masks
            w=rows[code][2]
            assert sha(' '.join(w))==r['sha256']
            ix=list(map(int,r['words'].split()))
            assert ix==sorted(set(ix)) and all(1<=i<=60 for i in ix)
            masks[code]=ix
    assert masks.keys()==rows.keys()
    return {k:[[x if j+1 not in masks[label(k,i)] else '□' for j,x in enumerate(w)]
               for i,w in enumerate(v)] for k,v in examples.items()}


def compile_masks(raw,directory,out):
    examples=inputs(raw)
    rows=phrases(examples)
    masks={}
    for i in range(2):
        d=json.loads((directory/('mask'+str(i)+'.json')).read_text())
        assert d.keys()=={k for k,(_,j,_) in rows.items() if j==i}
        masks.update(d)
    extra=directory/'extra.json'
    if extra.exists():
        for code,v in json.loads(extra.read_text()).items():
            masks[code]=sorted(set(masks[code]+v))
    table=[[k,sha(' '.join(w)),' '.join(map(str,masks[k]))] for k,(_,j,w) in rows.items()]
    out.mkdir()
    U.write(out,'masks.csv','code sha256 words',table)
    replicate=restore(examples,out/'masks.csv')
    print('Masked',sum(len(v) for v in masks.values()),'of 4800 tokens.')
    with (out/'check.txt').open('x') as f:
        for code,(k,i,_) in rows.items():
            w=replicate[k][i]
            print(code,*[str(j+1)+'='+x for j,x in enumerate(w)],file=f)


def match(cases):
    forms={k:{U.letters(x) for x in v[1] if x!='□' and U.letters(x)} for k,v in cases.items()}
    fraction={k:sum(bool(any(x in U.letters(t) for x in 'پچژگ') or U.letters(t).startswith('مي'))
                    for t in v[1]) for k,v in cases.items()}
    remaining=set(cases)
    result=[]
    while remaining:
        x=min(remaining)
        remaining.remove(x)
        def order(y):
            jac=Fraction(len(forms[x]&forms[y]),len(forms[x]|forms[y]) or 1)
            return abs(fraction[x]-fraction[y]),-jac,y
        y=min(remaining,key=order)
        remaining.remove(y)
        result.append((x,y))
    assert len(result)==20
    return result


def schedule(cases,seed,judge):
    rng=Random(int(sha('judges26|'+judge+'|'+seed),16))
    pairs=list(enumerate(match(cases),1))
    rng.shuffle(pairs)
    result=[]
    for number,(pair,(x,y)) in enumerate(pairs,1):
        before=[x,y]
        after=[x,y]
        rng.shuffle(before)
        rng.shuffle(after)
        result.append((number,pair,before,after))
    return result


def cards(cases,seed,judge):
    result=[]
    for number,pair,before,after in schedule(cases,seed,judge):
        result+=['Trial '+str(number)]
        for name,k,i in zip('12XY',before+after,[0,0,1,1]):
            result+=[name+'  '+' '.join(cases[k][i])]
        result+=['']
    return '\n'.join(result)+'\n'


def packet(raw,directory,maskfile):
    seed=(directory/'seed.txt').read_text().strip()
    assert sha(seed)==(HERE/'seed.sha256').read_text().strip()
    cases=restore(inputs(raw),maskfile)
    for j in 'AB':
        with (directory/(j+'.txt')).open('x') as f:
            f.write(cards(cases,seed,j))
    print('Prepared two sealed packets.')


def shared(a,b):
    def six(w):
        return {tuple(map(U.letters,w[i:i+6])) for i in range(len(w)-5)
                if '□' not in w[i:i+6] and all(U.letters(x) for x in w[i:i+6])}
    return any(six(x[0])&six(y[1]) for x in (a,b) for y in (a,b))


def detail(seq):
    n=len(seq)
    z=sum(seq)
    return dict(correct=z,total=n,p=sum(comb(n,i) for i in range(z,n+1))/2**n)


def judge(raw,data,out):
    seed=(data/'seed.txt').read_text().strip()
    assert sha(seed)==(HERE/'seed.sha256').read_text().strip()
    masked=restore(inputs(raw),data/'masks.csv')
    rows=[]
    flags=set()
    stats={}
    answers=defaultdict(dict)
    for reader in 'AB':
        with (data/(reader+'.csv')).open() as f:selections=list(csv.DictReader(f))
        assert len(selections)==20
        for response,(trial,pair,before,after) in zip(selections,schedule(masked,seed,reader)):
            assert int(response['trial'])==trial and response['choice'] in ['D','C']
            expected='D' if before==after else 'C'
            yes=int(expected==response['choice'])
            answers[reader][pair]=yes
            same=shared(masked[before[0]],masked[before[1]])
            if same or int(response['name']):flags.add(pair)
            rows.append([reader,trial,pair,*[label(k,0) for k in before],*[label(k,1) for k in after],
                         expected,response['choice'],yes,response['confidence'],int(same),response['name']])
    for reader in 'AB':
        v=answers[reader]
        stats[reader]=dict(all=detail(v.values()),without_flags=detail([v[n] for n in v if n not in flags]),
                packet_sha256=sha(cards(masked,seed,reader)))
    stats['excluded_pairs']=sorted(flags)
    stats['both_correct']=sum(answers['A'][i]*answers['B'][i] for i in range(1,21))
    stats['both_wrong']=sum(not(answers['A'][i] or answers['B'][i]) for i in range(1,21))
    out.mkdir()
    U.write(out,'results.csv','judge trial pair first second X Y key choice correct confidence six name',rows)
    (out/'summary.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)


if __name__=='__main__':
    if not __debug__:raise ValueError('Run without -O')
    fn={'blind':blind_files,'mask':compile_masks,'packet':packet,'score':judge}[sys.argv[1]]
    fn(*(Path(p) for p in sys.argv[2:]))
