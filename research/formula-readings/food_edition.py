"""Compare public HTML transcriptions, retaining the printed readings separately.
python3 -B food_edition.py OOL_BAB_HTML OOL_BH_HTML OUT
"""
import sys,re,html
from pathlib import Path
from hashlib import sha256
from food import edges,stages,eligible,write,norm

def paragraphs(p):
    body=p.read_text().split('<div class="tablet-content',1)[1].split('</div>',1)[0]
    return [html.unescape(re.sub('<[^>]*>',' ',row)) for row in
            re.findall(r'<p(?:\s[^>]*)?>(.*?)</p>',body,re.S)]

def main(a,b,out):
    rows=[]
    for pin,source,expected in [('BB00247',a,'75ecd243f9174b106e0a50d53e39239949a8fdecc5ba2b106ce8049b0797fbcc'),
                                ('BH00267',b,'98ac96e0d49e37a724e85ccc854a735bc418eb9511bec10673159c04b9cc9797')]:
        p=paragraphs(source)
        w=[t for row in p for v in row.split()if(t:=norm(v))]
        digest=sha256(' '.join(w).encode()).hexdigest()
        assert digest==expected,'body text changed'
        first,last,named=edges(w)
        triples=stages(w)
        if pin=='BB00247':
            assert w[338]=='لحق' and w[407]=='القيوم' and w[427]=='فكان'
            assert w[211]=='الالف' and w[1036]=='الانف'
            assert w[1198:1200]==['الحي','القيوم']
            assert list(eligible(triples))==[(414,415,416,'657',437,441,445,'567')]
        else:assert not (first or last or named or triples)
        rows.append(dict(work=pin,paragraphs=len(p),words=len(w),opening=len(first),
                        title=' '.join(str(t+1)for t in named),
                        closing=' '.join(str(t+1)for t,q in last),
                        orders=' '.join(f'{x+1}/{y+1}/{z+1}={o}' for x,y,z,o in triples),
                        sha256=digest))
    write(out/'food-editions.csv',rows)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
