"""Search for added words between secure passages. All text stays in memory.
python3 -B variants.py RAW DOCS SCREEN OUTPUT
Use only as a lead generator. Not a critical apparatus.
"""
import csv
from bisect import bisect_right
from collections import defaultdict
from difflib import SequenceMatcher
import itertools
from pathlib import Path
import re
import sys
from extend import units
from typed import letters, paras


def words(doc):
    w = []
    page = 0
    for i,p in enumerate(paras(doc)):
        m=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)',p)
        if m:
            page=int(m[1] or m[2])
            p=p[m.end():]
        for form in p.split():
            t = letters(form)
            if t:
                w.append((t,page,i))
    return w


def locator(doc, reference):
    w = words(doc)
    s = ''.join(t for t,_,_ in w)
    assert s == reference
    offsets = list(itertools.accumulate(len(a[0]) for a in w))
    return w,offsets


def anchors(a,b,k=24):
    """Adjacent exact blocks of at least k letters in one ordered alignment.
    Keep net changes as well as gross length. A replacement may change word spacing.
    """
    blocks=[r for r in SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks() if r.size>=k]
    for left,right in zip(blocks,blocks[1:]):
        yield left.a+left.size,right.a,left.b+left.size,right.b


def controls():
    a = 'هذابيانفيالكتابوعلامةلتجربةتغيربعضالمواضعبكلاماخر'
    b = 'وهناكتظهرلناالكلماتالمتواليةعندالنظراليالكتاب'
    add = ' '.join(['اختبار']*12)
    extra = letters(add)
    x = list(anchors(a+b,a+extra+b))
    assert len(x)==1 and x[0][3]-x[0][2]==len(extra) and x[0][0]==x[0][1]
    assert not list(anchors(a+b,a+b))
    assert not list(anchors(a+b,extra+a+b))
    assert len(add.split())==12


def main(raw,docs,screen,out):
    controls()
    table = list(csv.DictReader((screen/'matches.csv').open()))
    accepted = [r for r in table if r['passed']=='1' and r['shift']=='0']
    assert not any(r['passed']=='1' and r['shift']!='0' for r in table), 'report any shifted matches separately'
    select = {r['pin'] for r in accepted}
    lines = defaultdict(list)
    for line in (raw/'forms.tsv').open():
        if line.split('\t',1)[0] in select:
            pin,n,*parts=line.split()
            lines[pin].append((int(n),parts))
    lookup = {(c.pin,c.first,c.last):c for c in units.sources(raw) if c.delta==0}
    gaps,stats = [],[]
    for v in sorted(set(int(r['volume']) for r in accepted)):
        doc = docs/('typed%d.docx'%v)
        text,loc = units.page_text(doc)
        w,off = locator(doc,text)
        for r in accepted:
            if int(r['volume'])!=v:
                continue
            p,f,l = r['pin'],int(r['first']),int(r['last'])
            c = lookup[p,f,l]
            src = [letters(t) for n,parts in sorted(lines[p]) if f<=n<=l for t in parts][:-1]
            assert ''.join(src)==c.text
            so = list(itertools.accumulate(map(len,src)))
            a,b = int(r['begin']),int(r['end'])
            ranges = list(anchors(c.text,text[a:b]))
            current=[]
            for i,j,x,y in ranges:
                u,stop = bisect_right(off,a+x),bisect_right(off,a+y-1)+1
                added = stop-u if x<y else 0
                baseline=bisect_right(so,j-1)-bisect_right(so,i)+1 if i<j else 0
                current.append((added,baseline,added-baseline,y-x-(j-i)))
                if added>=12 or added-baseline>=8 or y-x-(j-i)>=30:
                    gaps.append([v,p,f,l,i,j,a+x,a+y,u,stop,loc[a+x][0],loc[a+x][1],added,baseline,added-baseline])
            stats.append([v,p,f,l,len(ranges),max([0]+[q[0] for q in current]),max([0]+[q[2] for q in current]),
                          max([0]+[q[3] for q in current])])
    out.mkdir()
    units.write(out,'candidates.csv','volume pin first last q_begin q_end begin end w_start w_stop page para touched host_touched difference',gaps)
    units.write(out,'totals.csv','volume pin first last between_anchors max_touched max_net max_net_letters',stats)


if __name__=='__main__':
    main(*(Path(x) for x in sys.argv[1:]))
