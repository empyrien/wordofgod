"""Quantify the packet's long parallel with the Kitab-i-Ahd. Post hoc collation.
Usage: python3 -B covenant.py PREPARED_INVENTORY PRIVATE_SCAN_DIR OUTPUT.csv
"""
from pathlib import Path
from itertools import takewhile
from hashlib import sha256
import sys
from packet import close,read,write,letters,doc_words

def main(raw,private,out):
    paragraphs = {}
    with (raw/'forms.tsv').open() as f:
        for line in f:
            if line.startswith('BH00003\t'):
                _,p,*q=line.split()
                paragraphs[int(p)]=q
    first=next(i for i,w in enumerate(paragraphs[2]) if letters(w)=='امروز')
    quote=paragraphs[2][first:]+paragraphs[3]
    target=letters(''.join(quote))
    assert target.startswith(letters('امروز روزیست بزرگ'))
    assert target.endswith(letters('بذکری العزیز البدیع'))
    assert letters('و راستی تمسک نماید') in target
    files={r['witness']:r for r in read(private/'prep/witness-manifest.tsv')}
    result=[]
    for v,a,b in [(19,45517,45609),(32,51274,51369),(41,22712,22807)]:
        info=files[str(v)]
        p=Path(info['docx'])
        assert sha256(p.read_bytes()).hexdigest()==info['sha256']
        words=list(doc_words(p))
        begin=next(i for i in range(a,b) if letters(words[i])=='امروز')
        assert letters(''.join(words[a:begin]))==letters('یا جعفر قبل قلی خ ا')
        s=letters(''.join(words[begin:b]))
        assert letters('بحق توجه نماید') in s
        assert s.endswith(letters('بذکری العزیز البدیع'))
        def common(x,y):
            return sum(1 for _ in takewhile(lambda z:z[0]==z[1],zip(x,y)))
        result.append(dict(volume=v,from_word=begin,until_word=b,words=b-begin,
                           letters=len(s),p2_first_word=first+1,p2_count=len(paragraphs[2])-first,
                           p3_count=len(paragraphs[3]),target_words=len(quote),
                           target_letters=len(target),edits=close(s,target),
                           same_start=common(s,target),same_end=common(s[::-1],target[::-1])))
    write(out,' '.join(result[0]),result)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
