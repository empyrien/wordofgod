"""Check how far a fixed thousand-word extent depends on the transcription.
python3 -B count.py COLLECTION RAW DOCS OUT
"""
from pathlib import Path
from hashlib import sha256
import sys
import tarfile
import unicodedata as ud
import re
from extend import units
from typed import letters, paras


def spans(t):
    def letter(ch):
        return ud.category(ch).startswith('L') and 'ARABIC' in ud.name(ch,'')
    total = strict = 0
    pending = strict_pending = False
    for ch in ud.normalize('NFKC', t):
        if ud.category(ch).startswith('M') or ch=='ـ':
            continue
        if ch in ('\u200c','\u200d'):
            strict_pending=False
            continue
        if letter(ch):
            total+=int(not pending)
            strict+=int(not strict_pending)
            pending = strict_pending = True
        else:
            pending = strict_pending = False
    return total, strict


def counts(t):
    ws=t.split()
    return [len(ws),sum(bool(letters(x)) for x in ws),*spans(t),len(letters(t)),
            sha256(letters(t).encode()).hexdigest()]


def section(label, t):
    # Match a unique transition, not the more common invocation in isolation.
    s = letters(t)
    before = letters('انّه هو المقتدر القدیر')
    first = letters('یا قلم اذکر من')
    end = letters('الحمد للّه ربّ العالمین')
    assert s.count(before+first)==1
    a=s.index(before+first)+len(before)
    b=s.index(end,a)+len(end)
    # Map back to original characters and retain spacing inside the chosen bounds.
    i=j=0
    k=0
    for pos,ch in enumerate(t):
        lk=len(letters(ch))
        if lk and k==a:
            i=pos
        k+=lk
        if k==b:
            j=pos+1
            break
    assert i and j and letters(t[i:j])==s[a:b],label
    return t[i:j]


def read(doc):
    result=[]
    for line in paras(doc):
        s=re.sub(r'^\s*(?:\[\s*\d+\s*\]|[*\s]*ص\s*\d+[*\s]*)','',line)
        result.append(s)
    return '\n'.join(result)


def main(coll,raw,docs,out):
    with tarfile.open(coll/'original-a.tar') as f:
        t = f.extractfile('original_texts - copy/BH00043.txt').read().decode('utf-8-sig')
    ps=[s for s in t.splitlines() if s.strip()]
    assert len(ps)==86 and letters(ps[76].split()[-1])==letters('انتهی')
    q=section('source',t)
    assert letters(q)==letters('\n'.join(ps[58:76])+' '+' '.join(ps[76].split()[:-1]))
    words={}
    for line in (raw/'forms.tsv').open():
        if line.startswith('BH00043\t'):
            _,n,*ws=line.split()
            words[int(n)]=ws
    assert letters(words[77].pop())==letters('انتهی')
    early=' '.join(w for n in range(37,59) for w in words[n])
    late=' '.join(w for n in range(59,78) for w in words[n])
    assert letters(q)==letters(late)
    results=[['PI_37_58_prepared',*counts(early)],
             ['PI_59_77_prepared',*counts(late)],
             ['PI_59_77_original',*counts(q)],
             ['PI_59_77_with_stop',*counts('\n'.join(ps[58:77]))]]
    for v in [15,26]:
        doc=docs/('typed%d.docx'%v)
        t=read(doc)
        s=section(v,t)
        results.append([f'INBA{v}',*counts(s)])
        note=r'مقابله\s*شد'
        hits=re.findall(note,s)
        if hits:
            assert len(hits)==1
            results.append([f'INBA{v}_without_collation',*counts(re.sub(note,' ',s))])
    out.mkdir()
    units.write(out,'counts.csv','source whitespace with_letters letter_runs split_joiners letters normalized_sha256',results)


if __name__=='__main__':
    main(*(Path(x) for x in sys.argv[1:]))
