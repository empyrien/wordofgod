"""The 28 slots in BB00011 paragraph 192 and the alphabet hypotheses in waw-plan.md.

All positions one based, with the printed double spelling indexed as two
words in PI. A single slot has two alternative positions. No reordered
words. Noun bases represent the readings used for a morphology comparison.
See also literal spelling, endings and abjad sum alternatives.
"""
from pathlib import Path
import argparse
from collections import Counter
from random import Random
import json

from waw import BIDI, normalize, alternatives, inclusion, txt
from invocation import numeric, VALUES

PIN="BB00011"
ABJAD="ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
HIJA="ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
FOLD=str.maketrans("ةئؤء","هيوا")
assert len(ABJAD)==len(HIJA)==len(set(HIJA))==28 and set(ABJAD)==set(HIJA)
N=28
DRAWS=99999
SEED=291928
NOUNS1=("بهاء جلال جمال عظمة نور رحمة كمال كلمات عز مشية "
        "علم قدرة رضاء مسائل شرف سلطان ملك علاء منن كلمات "
        "ظهورات تجليات دلالات علامات جبروت ملكوت ذكر حيات").split()
NOUNS2=("بهاء جلال جمال عظمة نور رحمة كلمات اسماء عزة مشية "
        "قدرة علم قول مسائل شرف سلطان ملك من علاء ايات "
        "ظهورات تجليات علامات دلالات كافوريات سازجيات مجرديات جواهرات").split()
assert len(NOUNS1)==len(NOUNS2)==N


def suffix(stem,who):
    """Possessive spelling. Check the hamza seat and the final t."""
    if stem[-1] in "ةء":
        stem=stem[:-1]+{"ة":"ت","ء":"ئ"}[stem[-1]]
    return stem+who


def get_text(path):
    return next(dict(r) for key,_,r in inclusion.readings(path) if key==PIN)


def two(text):
    z=normalize(text.translate(BIDI)).split()
    assert len(z)==257 and z[235:238]==["وسازجياتك","ساذجياتك","ساذجياتي"]
    comp=[j for j,w in enumerate(z) if w=="عند"]
    assert len(comp)==28 and z[comp[-1]+2:185]==(
        "فيك عليك بدل ما ينسب الي بما ينسب اليك واجعل".split())
    assert z[19]=="عندك" and z[24]=="لديك"
    assert z[242:245]==["اذ","كل","ذلك"]
    # A key is the order in the source. First count comparisons,
    # then requests. The labels do not assume that two at a given
    # number represent the same base.
    positions=[]
    forms={}
    for panel,sequence in (("comparison",NOUNS1),("request",NOUNS2)):
        for reading in ("first","editorial"):
            noun1=sequence[:]
            noun2=sequence[:]
            if panel=="comparison":
                noun2[8]="عزة"
            else:
                noun2[25]="ساذجيات"
                if reading=="editorial":
                    noun1[25]="ساذجيات"
            s=normalize(alternatives(text.translate(BIDI),reading)).split()
            assert len(s)==256 and s[:235]==z[:235] and s[236:]==z[237:]
            names=("left","right","left_no_conj","right_no_conj","noun_left","noun_right")
            acc={k:[] for k in names}
            for i in range(N):
                if panel=="comparison":
                    u,v=comp[i]-1,comp[i]+1
                    assert s[u]==(suffix(noun1[i],"ي") if i<10 else noun1[i])
                    assert s[v]==suffix(noun2[i],"ك")
                    a,b=u+1,v+1
                    gap="" if i==0 else comp[i]-comp[i-1]
                    no1,no2=s[u],s[v]
                else:
                    u,v=185+2*i,186+2*i
                    a=u+1+int(i>25 or i==25 and reading=="editorial")
                    b=v+1+int(i>=25)
                    gap="" if i==0 else 2
                    prefix="" if i==0 or i==25 and reading=="editorial" else "و"
                    no1,no2=suffix(noun1[i],"ك"),suffix(noun2[i],"ي")
                    assert prefix+no1==s[u] and no2==s[v]
                assert z[a-1]==s[u] and z[b-1]==s[v]
                positions.append([panel,reading,i+1,a,s[u],b,s[v],gap,
                                  no1,no2,noun1[i],noun2[i]])
                for key,w in zip(names,(s[u],s[v],no1,no2,noun1[i],noun2[i])):
                    acc[key].append(w)
            for kind,items in acc.items():
                forms[panel,reading,kind]=items
    return positions,forms


def titles(text):
    # From the printed inventory. Positions correspond to the actual first,
    # last and dependent words. Two invocations have more than three tokens.
    z=normalize(text.translate(BIDI)).split()
    assert z[16:19]==["حروف","الثمانية","والعشرين"]
    assert len(z)==93
    i=34
    out=[]
    for j in range(1,20):
        k=i+3+int(j in (5,19))
        out.append([j,i+1,k," ".join(z[i:k]),z[k-1]])
        i=k
    assert i==len(z)
    return out

def hypotheses(forms):
    """Both alphabets and directions. Each row is one explicit equality."""
    for labels,ws in forms.items():
        sums=[numeric(v) for v in ws]
        for alphabet,letters in (("abjad",ABJAD),("hija",HIJA)):
            for direction,step in (("forward",1),("reverse",-1)):
                order=list(letters[::step])
                ordinal=list(range(1,N+1))[::step]
                weights=[VALUES[c] for c in order]
                key=(*labels,alphabet,direction)
                for place,idx in (("initial",0),("final",-1)):
                    chars=[w[idx] for w in ws]
                    yield (*key,place,"as_is"),chars,order
                    yield (*key,place,"fold"),[c.translate(FOLD) for c in chars],order
                for profile in ("h1_y10","h0_y1","h0_y10","h1_y1"):
                    full=[v[profile] for v in sums]
                    residue=[v%N for v in full]
                    # State both conventions for zero at the 28th ordinal.
                    yield (*key,"residue_ordinal",profile),residue,ordinal
                    yield (*key,"residue_ordinal_zero",profile),residue,[w%N for w in ordinal]
                    yield (*key,"sum_weight",profile),full,weights
                    yield (*key,"residue_weight",profile),residue,weights
                    yield (*key,"residue_residue",profile),residue,[w%N for w in weights]


def matrices(forms):
    """Deduplicate by exact equivalence on *all* assignments, not only on the data."""
    unique={}
    for key,left,right in hypotheses(forms):
        signature=tuple((i,j) for i,x in enumerate(left) for j,y in enumerate(right) if x==y)
        unique.setdefault(signature,[]).append(key)
    return unique


def single(matrix,permutation):
    # Score +k compares slot i to the shuffled target at (i+k) modulo N.
    result=[0]*N
    for i,j in matrix:
        result[(permutation.index(j)-i)%N]+=1
    return result


def by_trial(matrices,sample):
    """Distribution of the maximum over all tests. See check() for a slow comparison."""
    import numpy as np
    inv=np.argsort(sample,axis=1)
    m=len(inv)
    ans=np.zeros((m,N),dtype=np.int16)
    origin=np.arange(m)[:,None]*N
    for matrix in matrices:
        if not matrix:
            continue
        i,j=np.asarray(matrix,dtype=int).T
        which=origin+(inv[:,j]-i)%N
        table=np.bincount(which.ravel(),minlength=m*N).reshape(m,N)
        np.maximum(ans,table,out=ans)
    return ans


def batch(n,seed):
    rng=Random(seed)
    for j in range(n):
        row=list(range(N))
        rng.shuffle(row)
        yield row


def check():
    # Test zero, arbitrary rotations, a diagonal and shared letter weights.
    cells=[(),tuple((i,i) for i in range(N)),tuple((i,3) for i in range(N)),
           ((4,7),(4,9),(9,6)),tuple((i,q) for i in range(N) for q in range(2,5))]
    sample=[list(range(N)),list(range(N))[::-1],*batch(16,4)]
    assert single(cells[1],sample[0])==[N]+[0]*(N-1)
    assert single(cells[1],sample[1])==[0,2]*(N//2)
    assert single(cells[2],sample[0])==[1]*N
    for just in [[m] for m in cells]+[cells]:
        expected=[[max(k) for k in zip(*(single(m,p) for m in just))] for p in sample]
        assert by_trial(just,sample).tolist()==expected
    assert numeric("شيء")["h1_y10"]==311
    assert numeric("كل شيء")["h1_y10"]==361


def reference(unique,n=DRAWS):
    """Slow direct check against all named tests for the unshuffled vectors."""
    identity=list(range(N))
    built={k:single(matrix,identity) for matrix,keys in unique.items() for k in keys}
    top=[max(q) for q in zip(*built.values())]
    tested=0
    hist0=Counter()
    hist_all=Counter()
    orders=batch(n,SEED)
    while tested<n:
        group=[next(orders) for _ in range(min(1024,n-tested))]
        scores=by_trial(unique,group)
        if tested==0:
            for r,p in enumerate(group[:10]):
                assert scores[r].tolist()==[max(q) for q in zip(*(single(m,p) for m in unique))]
        hist0.update(scores[:,0].tolist())
        hist_all.update(scores.max(axis=1).tolist())
        tested+=len(group)
    result=dict(seed=SEED,tests=len(built),matrices=len(unique),shuffles=tested,best_at_each_rotation=top)
    for kind,value,hist in (("fixed",top[0],hist0),("all",max(top),hist_all)):
        tail=sum(v for k,v in hist.items() if k>=value)
        result[kind]=dict(best=value,null_counts=dict(sorted(hist.items())),at_least=tail,tail_plus_one=(tail+1)/(n+1))
    return built,result


def run(source,destination,n=DRAWS):
    raw=get_text(source)
    rows,forms=two(raw[192])
    destination.mkdir(exist_ok=True,parents=True)
    txt(rows,destination,"waw-slots.csv",
        "series bracket slot position1 first position2 second stride no_conj1 no_conj2 noun1 noun2")
    txt(titles(raw[197]),destination,"waw-names.csv","slot first last invocation epithet")
    cells=matrices(forms)
    built,report=reference(cells,n)
    where=[]
    for key,a,b in hypotheses(forms):
        identical=[i+1 for i in range(N) if a[i]==b[i]]
        # A second direct check, this time not using a compatibility matrix.
        assert built[key]==[sum(x==y for x,y in zip(a,b[k:]+b[:k])) for k in range(N)]
        where.append([*key,len(identical)," ".join(str(i) for i in identical),*built[key][1:]])
    cols="series bracket form alphabet direction test spelling fixed matching_slots "+" ".join("r"+str(i) for i in range(1,N))
    txt(where,destination,"waw-letters.csv",cols)
    assert len(where)==len(built)
    (destination/"waw-null.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("collection",type=Path,nargs="?")
    ap.add_argument("dest",type=Path,nargs="?")
    args=ap.parse_args()
    check()
    if args.collection:
        run(args.collection,args.dest)
