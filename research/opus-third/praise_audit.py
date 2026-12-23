"""Reconstruct word series by a second parser and check the recorded decisions.

python3 -B praise_audit.py COLLECTION QURAN_JSON PRAYERS FRESH.json

Uses the same document reader and tokenization as praise.py, but neither its
dictionary nor its selection, response grouping or scoring functions.
"""
from collections import Counter
from pathlib import Path
import json
import re
import sys

from actions import pieces
from check_actions import streams
from order_check import load, encoded, put

HOME = Path(__file__).parent / 'trial/praise'
SYMS = 'SQWMBKHLNJTVR'
ROOTS = dict(zip('سبح قدس وحد عظم كبر عرف حمد هلل نزه مجد شكر وصف شرك'.split(), SYMS))
NOUNS = dict(zip('تسبيح تقديس توحيد تعظيم تكبير عرفان تحميد تهليل تنزيه تمجيد شكر وصف اشراك'.split(), SYMS))
PAST = re.compile('([ان])(...)(نك|ك|تك)')
GROUP = re.compile('ت(...)(ون|وا|ن)(الله)?')
NOUN = re.compile('('+'|'.join(NOUNS)+')(ها|كم|هم|نا|ي|ك|ه)?')


def parse(word, strict=False):
    # The waw in a bare وصف or وصفك is part of the stem itself.
    a = NOUN.fullmatch(word)
    if a:
        return 'noun', NOUNS[a[1]], word
    x = word[1:] if word.startswith(('ف','و')) else word
    a = PAST.fullmatch(x)
    if a and a[2] in ROOTS:
        if a[3]=='تك' and (strict or a[1]!='ا' or a[2] not in ('وحد','كبر')):
            return
        return ('singular' if a[1]=='ا' else 'plural', ROOTS[a[2]], x)
    a = GROUP.fullmatch(x)
    if a and a[1] in ROOTS:
        return ('address', ROOTS[a[1]], x)
    a = NOUN.fullmatch(x)
    if a:
        return 'noun', NOUNS[a[1]], x
    if x.startswith('ال') and x[2:] in NOUNS:
        return 'noun', NOUNS[x[2:]], x


def rebuild(seg, events, strict):
    """Local test at each S, Q, or W looking back to decide if this is a repeat."""
    for noun in (False, True):
        z = [(j, tag, key, body) for j, tag, key, body in events
             if (tag=='noun')==noun and not(strict and body in ('اوحدتك','اكبرتك'))]
        for i,(j, tag, key, body) in enumerate(z):
            if key not in 'SQW':
                continue
            if i and j-z[i-1][0]<=16 and (tag,key)==z[i-1][1:3]:
                continue
            seq = [(j,key,body)]
            last = j
            for k,other,letter,spelling in z[i+1:]:
                if other!=tag or k-last>16:
                    break
                last=k
                if seq[-1][1]!=letter:
                    seq.append((k,letter,spelling))
                    if len(seq)==5:
                        break
            order=''.join(t[1] for t in seq)
            xy=order[:2]
            adr=(seg[j].par,seg[j].word)
            yield ('solo',tag,adr,key,order[1:2] or '-')
            if xy not in ('SQ','QS'):
                continue
            want=''
            if xy=='SQ' and not noun:
                want={'singular':'اوحدنك','plural':'نوحدنك'}.get(tag)
                if not want:
                    want='توحد'+seq[1][2].split('الله')[0][4:]
            correct=bool(want and len(seq)>2 and seq[2][2]==want)
            positions=tuple((seg[k].par,seg[k].word) for k,_,_ in seq)
            yield ('pair',tag,adr,xy,order[2:],correct,positions)


def projected(rec):
    if rec['kind']=='solo':
        return ('solo',rec['tag'],tuple(rec['first'][:2]),rec['key'],rec['after'])
    return ('pair',rec['tag'],tuple(rec['first'][:2]),rec['pair'],rec['tail'],rec['exact'],
            tuple(tuple(group[0][:2]) for group in rec['bundle']))


def check(src,quran,prayers,target):
    dic=load(HOME/'dictionary.json')
    for category in ('verbs','nouns'):
        for w,item in dic[category].items():
            assert list(parse(w))==[item[0],item[1],item[3]],(w,item)
    cases=list(map(json.loads,(HOME/'cases.jsonl').read_text().splitlines()))
    expected=Counter()
    for r in cases:
        if r.get('kind') not in ('pair','solo'):
            continue
        for bit in (1,2):
            if bit & r['use']:
                expected[bit,r['panel'],r['pin'],r['segment'],projected(r)]+=1
    table={}
    found=Counter()
    total=Counter()
    for panel,pin,fam,pars in streams(src,quran,prayers):
        total[panel]+=1
        for n,seg in enumerate(pieces(pars),1):
            events=[]
            for j,t in enumerate(seg):
                w=t.norm
                if w not in table:
                    table[w]=parse(w)
                    assert bool(table[w])==(w in dic['verbs'] or w in dic['nouns']),w
                if table[w]:
                    events.append((j,*table[w]))
            if not events:
                continue
            for bit in (1,2):
                for res in rebuild(seg,events,bit==2):
                    found[bit,panel,pin,n,res]+=1
    assert found==expected,(list((expected-found).items())[:1],list((found-expected).items())[:1])
    assert total==load(HOME/'manifest.json')['total']
    grouped=Counter((bit,rec[0]) for (bit,_,_,_,rec),n in found.items() for _ in range(n))
    first={}
    for rec in cases:
        if not(rec['use']&1) or rec.get('kind')!='pair' or rec['seen'] or rec['tag']=='noun' or rec['pair']!='SQ':
            continue
        first.setdefault((rec['panel'],rec['family']),rec)
    result={}
    for p in total:
        kept=[r for (k,_),r in first.items() if k==p and not r['shared']]
        assert sorted(x['pin'] for x in kept)==sorted(x['pin'] for x in load(HOME/'primary.json')['panels'][p]['sites']['verb_SQ'])
        result[p]=dict(openings=len(kept),third=Counter(x['tail'][:1] or '-' for x in kept),exact=sum(x['exact'] for x in kept))
    summary=dict(documents=total,spellings=len(table),entries={str(k):n for k,n in sorted(grouped.items())},families=result)
    print(summary)
    put(target,encoded(summary))


if __name__=='__main__':
    assert parse('وأقدسنك'.replace('أ','ا'))==('singular','Q','اقدسنك')
    assert parse('وتكبرواالله')==('address','B','تكبرواالله')
    assert parse('اكبرتك',True) is None
    assert parse('وصفه')==('noun','V','وصفه')
    assert parse('ووحدك') is None
    assert parse('وتعظيمك')==('noun','M','تعظيمك')
    if len(sys.argv)>1:
        check(*(Path(x) for x in sys.argv[1:]))
