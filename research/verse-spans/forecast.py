"""Save predicted alternatives using the visible tokens only."""
from restore import *
from hashlib import sha256


def blocks(folder):
    for n,w,p in qa(folder):
        g='train' if n<=65 else ('first' if n<=88 else 'second')
        yield g,str(n),str(n),w,p,0
    for pin,metadata,raw in records(folder,'BH'):
        w,p=[],[]
        for j,s in enumerate(paragraphs(raw),1):
            v=tokens(s)
            w.extend(v)
            p.extend([j]*len(v))
        for i in range(0,len(w),900):
            yield 'BH',pin+'.'+str(i//900+1),GROUP[pin],w[i:i+900],p[i:i+900],i


def forecasts(folder,q):
    im=Impute(q)
    out=[]
    for g,k,fam,w,p,offset in blocks(folder):
        if g=='train':continue
        visible=mask(w)
        for r in im.predict(k,visible):
            a=r['start']-1
            r.update(group=g,family=fam,paragraph=p[a],word=offset+a+1)
            out.append(r)
    return out


def save(name,data,write):
    path=HERE/name
    content=json.dumps(data,sort_keys=True,ensure_ascii=False,indent=1)+'\n'
    if write:path.write_text(content,encoding='utf-8')
    if path.read_text(encoding='utf-8')!=content:raise ValueError(name+' differs')
    print(name,sha256(content.encode()).hexdigest(),flush=True)


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('collection',type=Path)
    p.add_argument('quran',type=Path)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    return a.collection,quran(a.quran),a.write


if __name__=='__main__':
    folder,q,write=cli()
    data=forecasts(folder,q)
    print(Counter(r['group'] for r in data))
    save('forecasts.json',data,write)
