"""Build the role panel. Does not choose any numbers.
python3 -B observations.py RAW UD OUT
"""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import csv,json,sys
from labels import Model,file_hash

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'after-nineteen'))
from stream import records,representatives,alphabet,write

LANGS=['ar','fa']
DEVS='DET'
SPECIAL=[5,9,19,95,361]
CODES={'NOUN':'N','VERB':'V','GRAMMAR_ONLY':'G','ADJ':'O','OTHER':'O',None:'U'}


def dump(path,content):
    path.write_text(json.dumps(content,indent=2,sort_keys=True)+'\n',encoding='utf8')


def read(path):
    with path.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))


def loaders(ud):
    for fn,h in json.loads((HERE/'labels.json').read_text())['source_sha256'].items():
        assert file_hash(ud/fn)==h
    return {l:Model(ud/f'{l}-train.conllu') for l in LANGS}


def tagsets(ud,forms):
    return {l:[CODES[m.classify(t)[0]] for t in forms] for l,m in loaders(ud).items()}


def core(t):
    if len(t)>=5 and t[0] in 'وف':t=t[1:]
    if len(t)>=5 and t.startswith('ال'):t=t[2:]
    return t


def key(t):return ''.join(sorted(t))


def half(t):
    return 'AB'[sha256(('role-19/'+key(t)).encode()).digest()[0]%2]


def length(t):
    return int(len(t)>=3)+int(len(t)>=5)+int(len(t)>=7)


def freq(n):return int(n>=10)+int(n>=40)


def start(t):return 1 if t.startswith('ال') else 2 if t.startswith('و') else 3 if t.startswith('ف') else 0


def works(raw):
    keep=representatives(raw)
    for line in (raw/'records.tsv').open(encoding='utf8'):
        if line[:2] not in ('BB','BH'):continue
        h,f,l,s,n,*rest=line.split()
        if h not in keep:continue
        split='T' if h.startswith('BB') else 'D' if int(s)<3 else 'E'
        numbers=list(map(int,rest))
        assert numbers[int(n)]==len(numbers)-int(n)-1
        yield split,h,l,numbers[:int(n)],numbers[int(n)+1:]


def first_uses(words,ends):
    a=0
    seen=set()
    for b in ends:
        for j in range(a,b-1):
            i=words[j]
            if i in seen:continue
            seen.add(i)
            yield i,j,words[j+1],words[j-1] if j>a else 0
        a=b
    assert a==len(words)


def observations(raw,ud,out):
    assert list(first_uses([1,2,3,2,1,3,1],[2,2,7]))==[(1,0,2,0),(3,2,2,0),(2,3,1,3)]
    v,f=alphabet(raw)
    labels=tagsets(ud,f)
    assert all(l[0]=='U' for l in labels.values())
    stats=defaultdict(Counter)
    pairs=defaultdict(lambda:[0]*6)
    named=defaultdict(Counter)
    for split,h,l,b,w in works(raw):
        totals=stats[split+'_'+l]
        totals.update(dict(works=1,tokens=len(w)))
        if l not in LANGS:continue
        t=labels[l]
        for i,j,y,z in first_uses(w,b):
            if v[i]<=0:continue
            a=t[y]
            prev=t[z]
            totals['first']+=1
            totals['next_'+a]+=1
            r=pairs[split,l,i]
            r[0]+=1
            r[1]+=a=='N'
            r[2]+=a=='V'
            r[3]+=z>0
            r[4]+=prev=='N'
            r[5]+=prev=='V'
    devcores={core(f[i]) for (s,l,i),r in pairs.items() if s=='D' and r[0]>=3 and half(f[i])=='A'}
    rows=[]
    for (s,l,i),r in sorted(pairs.items()):
        t=f[i]
        n=r[0]
        if n<3:
            status='few'
        elif half(t)!=('A' if s=='D' else 'B'):
            status='partition'
        elif s!='D' and core(t) in devcores:
            status='relative'
        else:
            status='used'
        totals=stats[s+'_'+l]
        for z in ([totals,named[s+'_'+l+'_'+str(v[i])]] if v[i] in SPECIAL else [totals]):
            z[status+'_types']+=1
            z[status+'_uses']+=n
            if status=='used':
                z['nouns']+=r[1]
                z['verbs']+=r[2]
        if status!='used':continue
        rows.append([s,l,i,v[i],labels[l][i],length(t),freq(n),start(t),*r])
    used={s:{key(f[r[2]]) for r in rows if r[0]==s} for s in DEVS}
    assert not used['D']&(used['E']|used['T'])
    out.mkdir()
    write(out,'panel','split lang form number tag length freq initial families N V previous prev_N prev_V',rows)
    dump(out/'counts.json',dict(overview=stats,special=named,anagrams={k:len(t) for k,t in used.items()}))
    print('Total marker-language rows',len(rows))
    for k,x in sorted(stats.items()):
        if k.endswith('-'):continue
        print(k,*(x[c] for c in ['works','tokens','first','used_types','used_uses','nouns','verbs']))


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    observations(*(Path(p) for p in sys.argv[1:]))
