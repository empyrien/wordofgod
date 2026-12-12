"""All runs shared by three long arguments, and a collation of five passages."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations,permutations,product
from bisect import bisect_right
from difflib import SequenceMatcher
import sys,re,argparse
sys.dont_write_bytecode=True
from products import normalize,load,save
from quotations import clean
DOC=['BH00004','BH00006','BH00008','BH00005']
P='سبحانك اللهم فاشهد باني بذلك الكتاب قد اخذت عهد ولاية من تظهرنه عن كل شيء قبل عهد ولايتي و كفي بك و بمن امن باياتك علي شهداء و انك انت حسبي عليك توكلت و انك كنت علي كل شيء حسيبا'
A='ان يا شموس المرايا انتم الي شمس الحقيقة تنظرون فان قيامكم بها لو انتم تتبصرون كلكم كحيتان بالماء في البحر تتحركون'
B='لاشكون اليك ان يا مرآت جودي عن كل المرايا كل بالوانهم الي لينظرون'
C='و اجعل اللهم تلك الشجرة كلها له ليظهرن منها ثمرات ما قد خلق الله فيها لمن قد اراد الله ان يظهر به ما اراد'
X='فان يوم ظهوره اعلي الخلق مثل ادناه'
Y='لا انساب بينكم و لا افتخار الا بايمانكم به'
TESTS=dict(P=P,A=A,B=B,C=C,X=X,Y=Y,Ah=A.replace('الحقيقة','الحقيقه'),Bt=B.replace('مرآت','مرآة'),
           j1='يا شموس المرايا',j2='مرآة جودي عن كل المرايا',p1='فاشهد علي باني',p2='فاشهد باني')
FOLDS=str.maketrans('ؤئةء','ويها')
def norm(p):
    return normalize(p).replace(' ','')
def loose(s):
    return s.replace('مرات','مراة').translate(FOLDS)
def index(t):
    s='';pos=[];pnum=[];words=[]
    for j,p in enumerate(t,1):
        for w in normalize(p).split():
            pos.append(len(s));s+=w;words.append(w);pnum.append(j)
    return dict(s=s,z=loose(s),pos=pos,pars=pnum,words=words)
def where(ix,i):
    w=bisect_right(ix['pos'],i)
    return [i,w,ix['pars'][w-1]]
def count(v,n):
    return [m.start()for m in re.finditer(n,v)]
def scores(ix):
    rec={}
    for name,phrase in TESTS.items():
        s=norm(phrase);z=loose(s)
        vals=[count(ix['s'],s),count(ix['z'],z)]
        if any(vals):rec[name]=[[where(ix,j)for j in seq]for seq in vals]
    return rec

def short_spans(s,gram_index):
    out=defaultdict(list)
    for j in range(len(s)-11):
        q=s[j:j+12]
        for key in gram_index.get(q,()):out[key].append((j,q))
    return out
def best_gram(seq,n):
    seen=Counter();left=0;winner=(0,0,0)
    for k,(j,s)in enumerate(seq):
        seen[s]+=1
        while j+12-seq[left][0]>2*n:
            w=seq[left][1];seen[w]-=1
            if not seen[w]:del seen[w]
            left+=1
        if len(seen)>winner[0]:winner=(len(seen),seq[left][0],j+12)
    return winner

def blocks(d,k):
    # First collect unique k-grams on the shortest witness, then intersect.
    ref=min(range(len(d)),key=lambda i:len(d[i]['z']))
    s=d[ref]['z'];c=Counter(s[i:i+k]for i in range(len(s)-k+1))
    grams={g for g,n in c.items()if n==1}
    table=[]
    for a in d:
        s=a['z'];row={}
        for i in range(len(s)-k+1):
            g=s[i:i+k]
            if g in grams:row[g]=i if g not in row else -1
        grams={g for g in grams if row.get(g,-1)>=0}
        table.append(row)
    runs=[]
    for loc in sorted(tuple(t[g]for t in table)for g in grams):
        if runs and all(p==q+1 for p,q in zip(loc,runs[-1][1])):runs[-1][1]=loc
        else:runs.append([loc,loc])
    groups=[]
    for a,b in runs:
        end=[j+k for j in b]
        if groups and all(0<x-y<=80+k for x,y in zip(a,groups[-1][-1][1])):
            groups[-1].append((a,b,end))
        else:groups.append([(a,b,end)])
    return groups

def triplet(ix,keys,n,tracker):
    d=[ix[k]for k in keys]
    h=blocks(d,n);rows=[]
    for r in h:
        pos=r[0][0];end=r[-1][2]
        row=dict(start=[where(t,j)for t,j in zip(d,pos)],end=end,
                 common=sum(b[0]-a[0]for a,_,b in r),runs=len(r),sources=[])
        rows.append(row)
        for a,_,b in r:
            for j in range(a[0],b[0]-35):tracker[d[0]['z'][j:j+36]].append((row,j))
    loc=[[ent[0]for ent in row['start']]for row in rows]
    def rise(i,j):return all(x<y for x,y in zip(loc[i],loc[j]))
    path=[];rev=0
    for j in range(len(h)):
        before=[path[i]for i in range(j)if rise(i,j)]
        rev+=j-len(before)
        path.append(max(before,key=len,default=[])+[j])
    chains=[]
    for i,j in combinations(range(len(h)),2):
        if not rise(i,j) or loc[j][0]-loc[i][0]<100000 or any(loc[j][a]-loc[i][a]>=3000 for a in (1,2)):continue
        mids=[b for b in range(i+1,j) if rise(i,b)and rise(b,j)]
        for b,c in combinations(mids,2):
            if rise(b,c):chains.append([i,b,c,j])
    return dict(records=keys,k=n,blocks=rows,reversed_pairs=rev,longest=max(path,key=len,default=[]),compressed=chains)

def main(root):
    ix={k:index(t)for k,t in load(root,DOC)}
    tracker=defaultdict(list)
    triples=[triplet(ix,ks,n,tracker)for ks in combinations(DOC,3)for n in (24,36,48)]
    probes={};sources={};post={}
    tests={k:loose(norm(v))for k,v in TESTS.items()if k in 'PABCXY'}
    g=defaultdict(list);den={}
    for k,v in tests.items():
        vset={v[j:j+12]for j in range(len(v)-11)}
        for w in vset:g[w].append(k)
        den[k]=len(vset)
    totals=Counter()
    for pin,ps in load(root):
        if pin[:2]not in ('BB','BH'):continue
        totals[pin[:2]]+=1
        t=ix.get(pin)or index(ps)
        z=t['z']
        score=scores(t)
        if score:probes[pin]=score
        for key,q in short_spans(z,g).items():
            n,a,b=best_gram(q,len(tests[key]))
            if n>=.25*den[key]:sources.setdefault(pin,{})[key]=[n,where(t,a),b]
        if pin[:2]=='BB':
            matches=defaultdict(set);ref={}
            for j in range(len(z)-35):
                s=z[j:j+36]
                for row,r in tracker.get(s,()):
                    matches[id(row)].add(r)
                    ref[id(row)]=row
            for j,starts in matches.items():ref[j]['sources'].append([pin,len(starts)])
        if pin=='BH00005':
            start=24784
            end=max(i for i,x in enumerate(t['pars'],1)if x==235)
            for label,seq in [('before',t['words'][start-451:start-1]),('after',t['words'][end:end+450])]:
                s=''.join(seq);ps=['مستغاث','من اول عابدين و اول ساجدينم','من اول عابدين','اول ساجدين']
                post[label]=[s.find(norm(v)) for v in ps]
    orders={}
    for mode in (0,1):
        for pin,r in probes.items():
            for order in permutations('ABC'):
                variants=[r.get(k,[[],[]])[mode]for k in order]
                for a,b,c in product(*variants):
                    if a[1]<b[1]<c[1] and c[1]-a[1]<=450:
                        orders.setdefault(str(mode)+''.join(order),[]).append([pin,a[1],b[1],c[1]])
    for trial in triples:
        for row in trial['blocks']:row['sources'].sort(key=lambda a:(-a[1],a[0]))
    return dict(documents=totals,orders=orders,probes=probes,denominators=den,partial=sources,post=post,triples=triples)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    data=main(args.folder)
    save('chain.json',data,args.write)
    print(data['orders'],data['post'])
    for t in data['triples']:print(t['records'],t['k'],len(t['blocks']),t['reversed_pairs'],len(t['longest']),len(t['compressed']))
