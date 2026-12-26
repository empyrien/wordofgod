"""Check two precise deletion proposals, without editing the residual words.
python3 -B cuts.py PRIVATE_SCAN_DIR PREPARED_INVENTORY OUTPUT.csv
"""
from hashlib import sha256
from pathlib import Path
import sys
from gather_sites import read, write, paras, letters, doc_words
from packet import close


def main(scan, raw, dest):
    files = {}
    for r in read(scan/'prep/witness-manifest.tsv'):
        if r['witness'] in {'14','64','69'}:
            q = Path(r['docx'])
            assert sha256(q.read_bytes()).hexdigest()==r['sha256']
            files[int(r['witness'])] = q
    wanted = {('BB00005','1417'), ('BB00032','50'), ('BB00032','51')}
    pi = {}
    with (raw/'forms.tsv').open() as f:
        for l in f:
            if l.strip():
                h,p,*w = l.split()
                if (h,p) in wanted:
                    pi[h,p] = w
    short = letters(''.join(pi['BB00005','1417'][29:38]))
    assert short == letters('هذا علم عندالله لا عز من غیر حد وتشهدون')
    petition = letters(paras(files[14])[284])
    assert ''.join(letters(''.join(pi['BB00032',p])) for p in ['50','51']).count(petition)==1
    rows = []
    for h,p,v,l,a,b,r,z,target in [
        ('BB00005','1417',64,18305,18311,18327,18330,'من',short),
        ('BB00032','50-51',69,30261,30271,30286,30297,'له الا انت و',petition)]:
        w = list(doc_words(files[v]))
        left,mid,right = [letters(''.join(w[i:j])) for i,j in ((l,a),(a,b),(b,r))]
        x = letters(z)
        assert left.endswith(x) and mid.endswith(x)
        s = left+mid+right
        # Count every equivalent character cut of this length, to avoid
        # turning a possible mechanism into an exact scribal coordinate.
        variants = sum(s[:i]+s[i+len(mid):]==left+right
                       for i in range(len(left+right)+1))
        assert variants>=len(x)+1
        before,after = close(s,target),close(left+right,target)
        rows.append(dict(pin=h,paragraphs=p,volume=v,start=l,deleted_from=a,
                         deleted_until=b,end=r,deleted_words=b-a,letters=len(mid),
                         repeat=len(x),equivalent_cuts=variants,edits_before=before,
                         edits_after=after,exact=int(after==0)))
    assert [q['edits_after'] for q in rows]==[3,0]
    write(dest,' '.join(rows[0]),rows)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    main(*map(Path,sys.argv[1:]))
