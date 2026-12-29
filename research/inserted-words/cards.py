"""python3 -B cards.py RAW SCAN_DIR NEW_DIR [next]
No original-script packets are needed in the repository.
"""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ID = 'ref rp ri target tp ti'.split()


def digest(s):
    return sha256(s.encode('utf-8')).hexdigest()


def rows(p):
    with p.open(encoding='utf8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def dump(p, header, table):
    with p.open('w', encoding='utf8', newline='') as f:
        wr = csv.writer(f, delimiter='\t', lineterminator='\n')
        wr.writerow(header.split())
        wr.writerows(table)


def load(raw, paths):
    need = {(r['target'],int(r['tp'])) for r in paths}
    need.update((r['ref'],int(r['rp'])) for r in paths)
    forms, clean = {}, {}
    with (raw/'forms.tsv').open(encoding='utf8') as f:
        for line in f:
            if not line.strip():  # two records without paragraphs
                continue
            pin,para,words = (line.rstrip('\n')+'\t').split('\t',2)
            key = (pin,int(para))
            if key in need:
                forms[key] = words.rstrip('\t').split('\t')
    index = {}
    with (raw/'forms-index.tsv').open(encoding='utf8') as f:
        for line in f:
            n,_,word = line.rstrip('\n').split('\t')
            index[n] = word
    pins = {pin for pin,no in need}
    with (raw/'records.tsv').open(encoding='utf8') as f:
        for line in f:
            pin = line.partition(' ')[0]
            if pin not in pins:
                continue
            p = line.split()
            n = int(p[4])
            stops = [0]+list(map(int,p[5:5+n]))
            w = p[n+6:]
            assert len(w)==stops[-1]
            for j in range(1,n+1):
                key = (pin,j)
                if key in need:
                    clean[key] = [index[q] for q in w[stops[j-1]:stops[j]]]
                    assert len(clean[key])==len(forms[key])
    assert set(forms)==set(clean)==need
    return forms,clean


def gaps(r):
    return [(int(x)-1,int(n)) for x,n in (s.split(':') for s in r['gaps'].split(','))]


def indices(chunks):
    return [i for x,n in chunks for i in range(x,x+n)]


def read(words, ix):
    return ' '.join(words[i] for i in ix)


def key(r):
    return r['target'], int(r['tp'])


def panel(r):
    if r['target'].startswith('AB'):
        return 'AB'
    return '-' if r['ref'].startswith('AB') else r['target'][:2]


def address(r):
    return '/'.join(r[f] for f in ID)


def ballot(paths, clean):
    used, phrases, table = set(),set(),[]
    inventory = []
    for k, cap in [('BH',48),('BB',24),('AB',24)]:
        count = 0
        for r in sorted((r for r in paths if panel(r)==k),key=lambda r:digest(address(r))):
            words = read(clean[key(r)],indices(gaps(r)[:3]))
            assert len(words.split())>=6
            reason = ('cap' if count>=cap else 'work' if r['target'] in used else
                      'words' if words in phrases else 'read')
            inventory.append([address(r),digest(words),reason])
            if reason!='read':
                continue
            used.add(r['target'])
            phrases.add(words)
            table.append(r)
            count+=1
    return inventory,table


def alternatives(chunks, words, salt):
    pos = indices(chunks)
    n = len(pos)
    yield 'inserts',pos
    yield 'reverse',indices(chunks[::-1])
    yield 'mixed',sorted(pos,key=lambda i:digest(f'{salt}/mixed/{i}'))
    span = pos[-1]-pos[0]+1
    opts = [i for i in range(len(words)-span+1) if i!=pos[0]]
    if opts:
        start = min(opts,key=lambda i:digest(f'{salt}/shift/{i}'))
        yield 'shift',[i-pos[0]+start for i in pos]
    start = min(range(len(words)-n+1),key=lambda i:digest(f'{salt}/prose/{i}'))
    yield 'prose',list(range(start,start+n))


def packet(out,selected,forms,later):
    stage = 'next' if later else 'opening'
    items = []
    for r in selected:
        gs = gaps(r)
        chunks = gs[3:6] if later else gs[:3]
        if len(chunks)<3:
            continue
        words = forms[key(r)]
        tag = address(r)
        for kind,ix in alternatives(chunks,words,stage+'/'+tag):
            txt = read(words,ix)
            items.append((tag,kind,','.join(str(i+1) for i in ix),txt))
    unique = sorted({e[-1] for e in items},key=lambda s:digest(stage+'/item/'+s))
    cards = {s:str(i+1) for i,s in enumerate(unique)}
    dump(out/'key.tsv','path kind positions card sha256',
         ([x,y,z,cards[s],digest(s)] for x,y,z,s in items))
    count = max(1,(len(cards)+43)//44)
    for panel_name in ('a','b'):
        ix = sorted(unique,key=lambda s:digest(stage+'/'+panel_name+'/'+s))
        for number in range(count):
            with (out/f'{panel_name}{number+1}.txt').open('w',encoding='utf8') as f:
                for txt in ix[number::count]:
                    print(cards[txt],txt,file=f)
    (out/'instructions.txt').write_bytes((HERE/'instructions.txt').read_bytes())
    print(stage,len(items),'items',len(cards),'distinct',count,'packets per panel')


def main(raw,src,out,later):
    out.mkdir()
    paths = rows(src/'paths.tsv')
    forms,clean = load(raw,paths)
    for r in paths:
        a = clean[(r['ref'],int(r['rp']))]
        b = clean[key(r)]
        i,j,n = int(r['ri'])-1,int(r['ti'])-1,int(r['shared'])
        keep = set(indices(gaps(r)))
        assert [b[t] for t in range(j,j+n+len(keep)) if t not in keep]==a[i:i+n]
        assert len(a[i:i+n])==n
    counts,selected = ballot(paths,clean)
    print('selected',dict(Counter(panel(r) for r in selected)))
    dump(out/'chosen.tsv','path normalized decision',counts)
    packet(out,selected,forms,later)


if __name__=='__main__':
    assert len(sys.argv)==4 or (len(sys.argv)==5 and sys.argv[4]=='next')
    main(*map(Path,sys.argv[1:4]),len(sys.argv)>4)
