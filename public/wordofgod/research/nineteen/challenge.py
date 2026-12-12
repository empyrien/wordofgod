"""Checks selected after seeing the descriptive remainder signal."""
from prayers import Path,sys,read,save,records,normalize,paragraphs,LETTERS,FORMULA,np,Counter,Random
from counts import ABC, FOLD, abjad

def filter_rows(rows):
    freq=Counter(w for r in rows for w in set(r))
    return [[w for w in r if freq[w]<10 and abjad(w)] for r in rows]


def matrix(rows, mod, exclude=False):
    c=[]
    for i,row in enumerate(rows):
        x=[]
        for j in range(i+1,len(rows)):
            bags=[]
            for a,b in [(i,j),(j,i)]:
                banned=set(rows[b]) if exclude else set()
                h=np.bincount([abjad(w)%mod for w in rows[a] if w not in banned],minlength=mod)
                bags.append(h / max(1.,np.linalg.norm(h)))
            x.append(bags[0]@bags[1])
        c.extend(x)
    return np.array(c)


def diff(values, lab, keep=None):
    i,j=np.triu_indices(len(lab),1)
    mask=lab[i]==lab[j]
    k=np.ones_like(mask) if keep is None else keep[i]&keep[j]
    return float(np.mean(values[k&mask])-np.mean(values[k&~mask]))


def report(values):
    return dict(observed=round(float(values[0]),8), tail=int(np.sum(values>=values[0]-1e-10)),
                comparisons=len(values), p=float(np.mean(values>=values[0]-1e-10)))


def labels(lab,x,order):
    rng=Random(19261211)
    a=list(lab[order])
    sims=[a]
    for _ in range(49999):
        row=[]
        for i in range(0,19,5):
            block=a[i:i+5]
            rng.shuffle(block)
            row+=block
        sims.append(row)
    u,v=np.triu_indices(19,1)
    z=np.asarray(sims)[:,np.argsort(order)]
    mask=(z[:,u]==z[:,v]).astype(float)
    n=mask[0].sum()
    totals=mask@x
    return report(totals/n-(x.sum()-totals)/(len(x)-n))


def alphabet(rows, labs):
    idx=[]; chars=[]
    for i,row in enumerate(rows):
        for w in row:
            idx.append(i)
            chars.append([w.translate(FOLD).count(c) for c in ABC])
    features=np.asarray(chars,dtype=np.int32)
    canonical=list(map(abjad,ABC))
    assert (features@canonical).tolist()==[abjad(w) for r in rows for w in r]
    rng=Random(230771)
    perm=[canonical]
    for _ in range(9999):
        row=canonical.copy()
        rng.shuffle(row)
        perm.append(row)
    i,j=np.triu_indices(19,1)
    hist=[]
    for s in range(0,len(perm),100):
        a=np.array(perm[s:s+100],dtype=np.int32)
        keys=(a@features.T)%19+19*np.array(idx)+361*np.arange(len(a))[:,None]
        h=np.bincount(keys.ravel(),minlength=361*len(a)).reshape(-1,19,19)
        h=h/np.linalg.norm(h,axis=2,keepdims=True)
        hist.append((h@h.transpose(0,2,1))[:,i,j])
    full=np.vstack(hist)
    assert np.allclose(full[0],matrix(rows,19))
    result=[]
    for lab in labs:
        mask=lab[i]==lab[j]
        result.append(report(full[:,mask].mean(axis=1)-full[:,~mask].mean(axis=1)))
    return result


def analyze(folder):
    rows=filter_rows(read(folder))
    y=np.array(list(FORMULA))
    x=matrix(rows,19)
    length=np.array(list(map(len,rows)))
    clean=matrix(rows,19,True)
    result=dict(alphabet=alphabet(rows,[y])[0],
                by_length=labels(y,x,np.argsort(length,kind="stable")),
                rotation=report(np.array([diff(x,np.roll(y,k)) for k in range(19)])),
                interior=diff(x,y,(np.arange(19)>=2)&(np.arange(19)<17)),
                exclude_shared=labels(y,clean,np.arange(19)),
                omit_label={c:round(diff(x,y,y!=c),8) for c in sorted(set(y))},
                by_modulus={m:round(diff(matrix(rows,m),y),8) for m in range(2,41)})
    series={}
    for pin,meta,raw in records(folder,"BB"):
        if meta["Title"].startswith("Kitab al-Vahid "):
            n=int(meta["Title"].split()[2])
            if n<=19:
                series[n]=(pin,[w for w in normalize(" ".join(paragraphs(raw))).split()[50:] if w not in LETTERS])
    assert sorted(series)==list(range(1,20))
    vs=filter_rows([series[j][1] for j in sorted(series)])
    labs=[y,np.array(list("بسماللهالرحمنالرحيم"))]
    x=matrix(vs,19)
    out=dict(ids=[series[j][0] for j in sorted(series)],lengths=list(map(len,vs)))
    for lab,a in zip(labs,alphabet(vs,labs)):
        out["".join(lab)]=dict(local=labels(lab,x,np.arange(19)),alphabet=a)
    return dict(prayers=result,vahid=out)


if __name__=="__main__":
    result=analyze(Path(sys.argv[1]))
    save("challenge.json",result)
    print(result)
