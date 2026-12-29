"""Check a longer reading beside its short counterpart in volume 23.

python3 -B twins.py PRIVATE_SCAN PI LATER_POOLS OUTPUT
"""
import json
from pathlib import Path
import random
import string
import sys

from gather_sites import read, letters, paras, write
from endings import current
from novelty import read as encoded, edit_substring
from poems import cost


def seeds(q, k):
    # An occurrence with <= k edits leaves at least one of k+1 disjoint
    # pieces intact. Return the full window around every such seed.
    return [(i*len(q)//(k+1), q[i*len(q)//(k+1):(i+1)*len(q)//(k+1)]) for i in range(k+1)]


def lookup(query, pieces, text, k):
    n = len(query)
    hits = []
    for offset,seed in pieces:
        a = 0
        while (a:=text.find(seed,a))>=0:
            start = a-offset
            if start >= -k and start+n-k <= len(text):
                hits.append(start)
            a += 1
    last = -1
    for pos in sorted(set(hits)):
        left = max(0,pos-k)
        right = min(len(text),pos+n+k)
        if right <= last:
            continue
        last = right
        yield edit_substring(query,text[left:right])


def sanity():
    rng = random.Random(86029)
    for _ in range(200):
        q = ''.join(rng.choices('abce',k=rng.randint(8,30)))
        x = ''.join(rng.choices('abce',k=44))
        if rng.randrange(2):
            x = x[:13]+q[1:]+x[20:]
        k = len(q)//6
        assert min([k+1,*lookup(q,seeds(q,k),x,k)]) == min(k+1,edit_substring(q,x))


def main(scan, base, new, out):
    sanity()
    out.mkdir(parents=True,exist_ok=True)
    prep = scan/'prep'
    doc = next(Path(row['docx']) for row in read(prep/'witness-manifest.tsv') if row['witness']=='23')
    pp = paras(doc)
    # Heading, catchword and page line are outside the two bodies.
    a = letters(pp[649])
    s = letters(pp[651])
    b = s[s.index(letters('هو المشفق الکریم')):]+letters(pp[655])
    tokens = pp[655].split('ربّک الکریم ')[1].split(' البهآء')[0].split()
    assert len(tokens)==49
    mid = letters(' '.join(tokens))
    before = letters('افرحی ثم اشکری ربک الکریم')
    after = letters('البهاء علیک و علی کل')
    mapping = dict(zip(''.join(chr(i) for i in range(ord('ء'),ord('غ')+1))+
                       ''.join(chr(i) for i in range(ord('ف'),ord('ي')+1))+'پچژگ',
                       string.ascii_letters+string.digits))
    to = str.maketrans(mapping)
    now,change = current(prep,base,new)
    original = now['BH07906']
    assert 'BH07906' not in change
    assert (before+after).translate(to) in original
    assert before+mid+after in b and before+after in a
    a1,b1 = a.translate(to),b.replace(mid,'').translate(to)
    compare = dict(short=len(a),long=len(b),prepared=len(original),gap=len(mid),tokens=len(tokens),
                   short_to_prepared=cost(a1,original),rest_to_prepared=cost(b1,original),
                   short_to_rest=cost(a1,b1),occurs_after_short=a.index(before)+len(before),
                   occurs_after_long=b.index(before)+len(before))
    pieces = dict(whole=mid,opening=letters(' '.join(tokens[:17])),
                  first_join=before+after,long_join=before+mid+after)
    hits = []
    sizes = {}
    for label,collection in [('inventory',now.items()),('revision',change.items()),
                             ('companions',((v,s) for v,f,s,idx in encoded(prep/'witnesses.tsv')))]:
        sizes[label] = 0
        for pin,text in collection:
            sizes[label] += 1
            for fragment,plain in pieces.items():
                q = plain.translate(to)
                n = len(q)
                k = n*12//100
                d = min(lookup(q,seeds(q,k),text,k),default=k+1)
                if d<=k:
                    hits.append(dict(source=label,id=pin,fragment=fragment,letters=n,limit=k,
                                     edits=d,exact=text.count(q),offset=text.find(q)))
    result = dict(comparison=compare,counts=sizes)
    (out/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    write(out/'locations.csv','source id fragment letters limit edits exact offset',hits)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
