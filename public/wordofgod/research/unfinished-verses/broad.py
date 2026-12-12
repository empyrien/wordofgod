"""Sensitivity to spelling and to singular light. Count once per PI record."""
from garden import HERE,sys,Path,records,paragraphs,normalize,re,json,Counter

def audit(f):
    # Exclude 'fruits' from mirror. Permit attached conjunction, preposition and article.
    tags=[r'^[وف]?[بلك]?(?:ال)?(?:مرات|مراة|مرايا|مرءات)',r'انوار|نور',r'تجلي',r'خضر']
    rx=re.compile('|'.join('('+s+')' for s in tags))
    out={};full=[]
    for k,m,raw in records(f):
        w=normalize(' '.join(paragraphs(raw))).split()
        hits=[(j,str(t.lastindex)) for j,v in enumerate(w) if (t:=rx.search(v))]
        for width in [14,40]:
            keep=set()
            for z,(i,c) in enumerate(hits):
                pos={c:i}
                for j,d in hits[z+1:]:
                    if j-i>=width:break
                    pos.setdefault(d,j)
                    if len(pos)==4:break
                if len(pos)==4:
                    full.append([k,width,''.join(pos),[j+1 for j in pos.values()],[w[j] for j in pos.values()]])
                for test in ['123','124','134','234','1234']:
                    if set(test)<=pos.keys():keep.add(test)
            out.setdefault(str(width)+k[:2],Counter()).update(sorted(keep))
    out['all']=sorted(full)
    return out

if __name__=='__main__':
    d=audit(Path(sys.argv[1]))
    print({k:v for k,v in d.items() if k!='all'})
    print(d['all'][:10])
    path=HERE/'broad.json'
    if '--create' in sys.argv:
        with path.open('x') as h:h.write(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
    else:assert json.loads(path.read_text())==d
