"""Re-locate three short readings and measure the longer companion.
Usage: python3 -B hamd.py PRIVATE_SCAN_DIR PREPARED_INVENTORY OUTPUT.csv
PRIVATE_SCAN_DIR has prep/ as created by prepare.py. No images are read by
this script. The notes on the hands are a separate, visual comparison.
"""
import sys
from bisect import bisect_right
from hashlib import sha256
from pathlib import Path

from gather_sites import letters, doc_words, paras, read, write

# PI paragraph(s), short reading, paragraphs in the transcription of 14,
# left and right anchors for *both* forms, enclosed start/end in typed 69.
# End anchors reflect the spelling of the companion, including انطقت.
CHECKS = [
    ('15',95,99,'ظهوراته','وما كان الله ليذر الناس',
     'في ملكوت الاسماء','وان يشاء يعذبها'),
    ('20',126,130,'فلك العماء','عن ساحة قدسها',
     'على شجرة الطوبى','قد انطقت الاشارات'),
    ('50-51',284,284,'لا وهاب له الا انت و','تب علي يا محبوبي',
     'اغفر اللهم من لا استغفار','ولا غافر له الا انت و'),
]


def main(scan, inv, out):
    files = {}
    for r in read(scan/'prep/witness-manifest.tsv'):
        if r['witness'] in {'14','69'}:
            path = Path(r['docx'])
            assert sha256(path.read_bytes()).hexdigest() == r['sha256']
            files[r['witness']] = path
    short = paras(files['14'])
    long = list(doc_words(files['69']))
    coords = [(int(r['word_offset']),int(r['page']),int(r['paragraph']))
              for r in read(scan/'prep/coordinates.tsv') if r['witness']=='69']

    def at(i):
        return coords[bisect_right(coords,(i,10**9,10**9))-1][1:]

    pi = {}
    with (inv/'forms.tsv').open() as f:
        for line in f:
            if line.startswith('BB00032\t'):
                _, para, *words = line.split()
                pi[para] = letters(''.join(words))

    rows = [(i,r) for i,r in enumerate(read(scan/'review.tsv'),1)
            if r['record']=='BB00032' and r['witness']=='69']
    assert len(rows)==len(CHECKS)
    result = []
    for (i,r),(p,s,t,lft,rgt,start,end) in zip(rows,CHECKS):
        x,y = letters(lft),letters(rgt)
        assert ''.join(pi[a] for a in p.split('-')).count(x+y)==1
        if s!=t:
            assert [letters(h) for h in short[s+1:t]]==['ص','صفحه','ص']
            assert letters(short[s]).endswith(x) and letters(short[t]).startswith(y)
        else:
            assert letters(short[s]).count(x+y)==1
        a,b = int(r['union_word_begin']),int(r['union_word_end'])
        assert letters(''.join(long[a-10:a])).endswith(x)
        assert letters(''.join(long[b:b+10])).startswith(y)
        span = letters(''.join(long[a:b]))
        assert span.startswith(letters(start)) and span.endswith(letters(end))
        c,d = int(r['core_word_begin']),int(r['core_word_end'])
        pa,ia = at(a)
        pb,ib = at(b-1)
        result.append(dict(pi=p,para14a=s,para14b=t,review_row=i,passed_filter=r['review_priority'],
                           from69=a,until69=b,words=b-a,core=d-c,page69a=pa,page69b=pb,
                           para69a=ia,para69b=ib))
    write(out,' '.join(result[0]),result)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
