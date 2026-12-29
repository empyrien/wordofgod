"""Post-hoc test of a literal gap and locations in published comparison texts.
Run after refrains.py with PRIVATE_NOTES DOCS EXTRA OUTPUT.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import re
import sys
import xml.etree.ElementTree as ET

from gather_sites import HERE,letters,read,write
from refrains import distance


def sites(notes,out):
    short = notes.read_text().splitlines()
    hand = read(HERE/'refrain-pages.csv')
    alerts = read(out/'singletons.csv')
    assert len(short)==3*len(alerts)==3*len(hand)
    results=[]
    for i,(case,flag) in enumerate(zip(hand,alerts)):
        header,brief,full=short[3*i:3*i+3]
        count,pin,v,*_,mark=header.split()
        assert count==case['call']==str(i+1)
        assert pin==flag['pin'] and v==flag['volume']==case['volume']
        # The two intervals on either side of this marker were reciprocal matches.
        # Directly test the cost of deleting everything up to the next marker vs keeping it.
        before,gap,after=full.split(mark)
        assert len(brief.split(mark))==2
        reduced=before+mark+after
        n=len(full)-len(reduced)
        assert n==int(flag['extra_letters'])
        keep=distance(brief,full)
        drop=distance(brief,reduced)
        results.append(dict(call=i+1,pin=pin,volume=v,only=flag['only'],kind=case['kind'],
            proposed_letters=n,net_length=len(full)-len(brief),edits_keep=keep,edits_drop=drop,
            advantage=keep-drop,relative=round((keep-drop)/n,6)))
    write(out/'costs.csv','call pin volume only kind proposed_letters net_length edits_keep '
          'edits_drop advantage relative',results)
    return Counter(r['kind'] for r in results)


def published(docs,extra,out):
    tests = {
        'Additional': (docs/'additional-tablets-bahaullah.xhtml',
          '238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7'),
        'Days': (extra/'days.xhtml','c2dcec44182009585ca4a2bb029ee811be874cf6284d36353330e7d0cf0501dd')}
    locators = {
        '01/05 tandem':'فسبحان من خلق فسوی فسبحان من خلق فسوی',
        '02 divided':'وسط الضحی فسبحان من خلق فسوی',
        '04 sweetness':'فما احلی رضابها',
        '07 protect':'و در جوار قدرت',
        '08 change':'تبدلت عیش',
        '09 adornment':'لن یزینن هیاکلهن',
        '10 first triad':'بک یا معمور',
        '11 second triad':'بک یا حبیب بک یا طبیب',
        '22 first join':'الملک العدل الحکیم تبارک الذی',
        '22 clause':'محدث ما یرید بامره الغالب القدیر',
        '22 second join':'بسلطان عظیم تبارک الله محدث ما یرید'}
    rows=[]
    for label,(source,digest) in tests.items():
        assert sha256(source.read_bytes()).hexdigest()==digest
        raw=letters(''.join(ET.parse(source).getroot().itertext()))
        for test,phrase in locators.items():
            if label=='Days' and not test.startswith('22'):continue
            finds=list(re.finditer(letters(phrase),raw))
            rows.append(dict(source=label,locator=test,count=len(finds),
               offsets=' '.join(str(m.start()) for m in finds)))
    write(out/'printed.csv','source locator count offsets',rows)


if __name__=='__main__':
    src,docs,extra,out=map(Path,sys.argv[1:])
    print('Types of alert',dict(sites(src,out)))
    published(docs,extra,out)
