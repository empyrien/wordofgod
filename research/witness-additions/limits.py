"""Locate four joined readings in the prepared input and the typed companions.
python3 -B limits.py PRIVATE_SCAN_DIR PREPARED_INVENTORY OUTPUT.csv
The hand readings in limits.md were made separately.
"""
from hashlib import sha256
from bisect import bisect_right
from pathlib import Path
from itertools import accumulate
import sys

from gather_sites import read, write, doc_words, letters


def addresses(text, tests):
    """A literal location per positive, -1 for a term absent in this window."""
    return [text.find(letters(q)) for q in tests]


def main(folder, raw, dest):
    tests = [
        ('BB00383',5,[14,40,53,69],'مقام الفعل وان الله قد جعل له',[
            'بداية في نفسه','بالقدم','وما جعل الله له','في مقام الظهور','لعدم نفاد الفيض','رتبة الوجود']),
        ('BB00366',3,[14,40,53],'التي هي المشي',[
            'والكتاب','الحديث المروي','عز ذكره','بمشية','وكتاب','فمن زعم']),
        ('BB00366',6,[14,40,53],'الامر والخلق فداه',[
            'في مراتب الفعل','لم يصل الحكم','احكام البداء','اذا اتصل الحكم','فيمضي الله','ليس له']),
        ('BB00064',32,[14,40,53,67,69],'فاذا استقام احد',[
            'سر الايجاد','سر المداد','لوح السداد','فيوقن بالعيان','من الواحد','لا يصدر الا الواحد'])]
    witness = read(folder/'prep/witness-manifest.tsv')
    words = {}
    for r in witness:
        v = int(r['witness'])
        if v in {14,40,53,67,69}:
            p = Path(r['docx'])
            assert sha256(p.read_bytes()).hexdigest()==r['sha256']
            words[v] = [letters(w) for w in doc_words(p)]
    with (raw/'forms.tsv').open() as f:
        for l in f:
            if l.strip():
                h,i,*w = l.split()
                if h in {'BB00383','BB00366','BB00064'}:
                    words[h,int(i)] = [letters(x) for x in w if letters(x)]
    rows = []
    for pin,n,vols,anchor,terms in tests:
        for source in [(pin,n)] + vols:
            w = words[source]
            s = ''.join(w)
            a = letters(anchor)
            # Check all matches. Use the one followed by a literal last
            # anchor starting within 230 letters when the first recurs.
            loc = []
            start = 0
            while True:
                j = s.find(a,start)
                if j<0: break
                pos = addresses(s[j:j+340],terms)
                loc.append((j,pos))
                start = j+1
            if len(loc)>1:
                loc = [(j,p) for j,p in loc if 0<=p[-1]<230]
            if len(loc)!=1:
                raise AssertionError((pin,n,source,anchor,loc))
            j,offsets = loc[0]
            wi = bisect_right(list(accumulate(map(len,w),initial=0)),j)-1
            rows.append(dict(record=pin,paragraph=n,source='PI' if isinstance(source,tuple) else source,
                             word=wi,letter=j,**{'p'+str(i+1):v for i,v in enumerate(offsets)}))
    write(dest,' '.join(rows[0]),rows)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
