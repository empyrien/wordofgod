"""Two follow-ups. See yearly.md. python3 -B yearly.py RAW OUT typed92.docx"""
import csv
import sys
from pathlib import Path
from hashlib import sha256
import prayers
import typed


def main(raw,out,doc):
    prayers.QUERIES={'Years':('BH00018',17,18),'Short':('BH00085',41,41)}
    prayers.NAMED={'Years':['BH04461'],'Short':[]}
    prayers.main(raw,out)
    ps=typed.paras(doc)
    assert ps[741].strip()=='[ 352 ]' and ps[743].strip()=='[ 353 ]'
    b=typed.letters(ps[742]+ps[744])
    by={}
    for line in (raw/'forms.tsv').open(encoding='utf8'):
        if line.partition('\t')[0] in ('BH00018','BH04461'):
            p,n,*w=line.split()
            if p=='BH04461' or n in ('17','18'):
                by.setdefault(p,[]).extend(w)
    with (out/'typed92.csv').open('w') as g:
        tab=csv.writer(g,lineterminator='\n')
        tab.writerow('pin volume pages sha256 words letters typed_letters edit_cost groups typed_start typed_end'.split())
        for p,w in sorted(by.items()):
            a=typed.letters(''.join(w))
            l,r,cost,edits=typed.align(a,b)
            tab.writerow([p,92,'352-353',sha256(doc.read_bytes()).hexdigest(),len(w),len(a),r-l,cost,len(edits),l,r])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
