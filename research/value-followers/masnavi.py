"""Recount all exact 100s in the reference poem through the first nine hits.
python3 -B masnavi.py RAW REFERENCE_DOCX OUT
"""
from pathlib import Path
from hashlib import sha256
import csv,sys,zipfile
import xml.etree.ElementTree as ET
from coverage import save,records,alphabet
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'number-readings'))
import prepare

def main(raw,docx,out):
    assert sha256(docx.read_bytes()).hexdigest()=='38ad7e09bc25324f70685be48072f275652adaf21222201ab4eca5d52674dfd7'
    with zipfile.ZipFile(docx)as f:
        root=ET.fromstring(f.read('word/document.xml'))
    lines=[''.join(e.text or '' for e in p.iter() if e.tag.endswith('}t'))
           for p in root.iter() if p.tag.endswith('}p')]
    assert len(lines)==644
    ref=[prepare.inv.normalize(' '.join(lines[i:i+2])).split()for i in range(0,len(lines),2)]
    v,forms=alphabet(raw)
    _,_,_,b,w=next(r for r in records(raw,('BH',)) if r[0]=='BH00108')
    pi=[[forms[x] for x in w[j:k]]for j,k in zip([0]+b,b)]
    def hits(z):
        r=[];start=0
        for i,line in enumerate(z,1):
            for k,t in enumerate(line):
                if prepare.val(t)==100:
                    r.append((i,start+k+1,t,line[k+1]if k+1<len(line)else '-'))
            start+=len(line)
        return r
    a,c=hits(pi),hits(ref)
    rows=[]
    for k,((j,i,t,x),(h,m,y,b))in enumerate(zip(a[:9],c[:9]),1):
        assert (j,t,x)==(h,y,b)
        rows.append(dict(hit=k,couplet=j,PI_position=i,BRL_position=m,
                         marker=t,follower=x,number=prepare.val(t)))
    assert len(rows)==9
    save(out/'masnavi.csv',rows)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
