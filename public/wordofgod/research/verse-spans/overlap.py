"""How much of the receiving text matches BOTH parallel passages? Descriptive control."""
from double import *


def measure(w,a,b):
    out={}
    for k in (4,6):
        def covered(t):
            g={s for s,i in windows(t,k)}
            return {j for s,i in windows(w,k) if s in g for j in range(i,i+k)}
        x,y=covered(a),covered(b)
        out[str(k)]=dict(left=len(x),right=len(y),both=len(x&y),either=len(x|y))
    out['between_others']=longest(tuple(a),tuple(b))
    return out


if __name__=='__main__':
    folder,q,write=cli()
    data=json.loads((HERE/'rarity.json').read_text())
    sets={g:r['top']['ordered'][0] for g,r in data.items() if r.get('top',{}).get('ordered')}
    words={str(n):w for n,w,p in qa(folder)}
    need={k for r in sets.values() for k in [r['unit']]+r['others'] if '.' in k}
    for pin,meta,raw in records(folder):
        if not any(t.startswith(pin+'.') for t in need):continue
        z=[w for s in paragraphs(raw) for w in tokens(s)]
        for i in range(0,len(z),900):
            words[pin+'.'+str(i//900+1)]=z[i:i+900]
    results={}
    for g,r in sets.items():
        units=[r['unit']]+r['others']
        results[g]=dict(units=units,**measure(*(words[u] for u in units)))
    save('overlap.json',results,write)
