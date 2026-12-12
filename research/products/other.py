"""Additional order test, nonoverlapping source windows and written gate counts."""
import argparse,sys
sys.dont_write_bytecode=True
from itertools import combinations
from pathlib import Path
from collections import defaultdict,Counter
from products import normalize,load,save
from chain import index,norm,triplet,blocks,where,best_gram,short_spans
from rings import align,SECOND,FIRST,LAST,FRAME,SEL,ESW
GATES=['الاول','الثاني','الثالث','الرابع','الخامس']
NUM=['مرة واحدة','مرتين','ثلث مرة','اربعة مرة','خمسة مرة',
     'خمسة عشر مرة','ستة عشر مرة','سبعة عشر مرة','ثمانية عشر مرة','تسعة عشر مرة']
VALUES=dict(zip(map(norm,NUM),[1,2,3,4,5,15,16,17,18,19]))

def actual(s):
    starts=[s.index('باب'+v)for v in GATES]+[len(s)]
    ans=[]
    for i,w in enumerate(GATES):
        part=s[starts[i]+len(w)+3:starts[i+1]].removeprefix('سبحالله')
        ans.append(next(v for k,v in VALUES.items()if part.startswith(k)))
    return ans

def independent(t):
    z=t['BB00078']
    tracker=defaultdict(list)
    u=triplet(t,['BH00004',FRAME,ESW],36,tracker)
    r=defaultdict(Counter)
    for j in range(len(z['z'])-35):
        for a,pos in tracker.get(z['z'][j:j+36],()):
            r[a['start'][2][0]][where(z,j)[2]]+=1
    ref=sorted(r)
    pairs=Counter()
    for x,y in combinations(ref,2):
        a,b=r[x],r[y]
        tag='rise' if max(a)<min(b)else ('reversal' if min(a)>max(b)else 'tie or overlap')
        pairs[tag]+=1
    return dict(positions=r,pairs=pairs)

def compare(src,t):
    s=norm(src[FIRST][13])
    a=s.index('فلتراقبن');b=s.index('فانكمقدخلقتم',a)
    ring=norm('خاتم في يدي من يظهره الله')
    parts=[s[a:b],s[b:],norm(src[FIRST][14]).split(ring)[0]+ring]
    rows=[];q={}
    for i,p in enumerate(parts,1):
        u=norm(src[SEL][i-1]);grams={u[j:j+12]for j in range(len(u)-11)}
        rows.append(dict(length=[len(u),len(p)],edits=align(u,p),hits=len({p[j:j+12]for j in range(len(p)-11)}&grams),den=len(grams)))
        q['sel'+str(i)]=u.split('كخاتم')[0]
    f=norm(src[FRAME][109])
    q['first']=f[f.index('لاتحتجبن'):].split('كخاتم')[0]
    q['second']=f[f.index('انكانتواعداد'):].split('كخاتم')[0]
    return rows,q

def main(root):
    ks=['BH00033',FRAME,ESW,'BH00004','BB00078',SEL,FIRST,LAST,'BB00225','BB00478']
    src=dict(load(root,ks));t={k:index(v)for k,v in src.items()}
    triples=[triplet(t,ks[:3],n,defaultdict(list))for n in [24,36,48]]
    for u in triples:
        u['paragraphs']=len({b['start'][0][2]for b in u['blocks']})
        for b in u['blocks']:del b['sources']
    y=t['BH00033'];s=y['s'];v=s.index('يقلبكيفيشاءلمايشاءبمايشاء')
    opening=s.rindex('خاتم',0,v);w=where(y,opening)[1]
    gap=dict(site=where(y,opening),reading=s[opening:v],
             guesses=[s[opening:v]==norm('خاتم'+g)for g in ['ا في اصبع قدرته','ي در اصبع قدرتش']],
             prophet=norm('فانه لو يجعل ما علي الارض نبيا')in ''.join(y['words'][w-81:w-1]))
    edges,words=compare(src,t)
    indexq=defaultdict(set);den={}
    for label,q in words.items():
        grams={q[i:i+12]for i in range(len(q)-11)}
        den[label]=len(grams)
        for g in grams:indexq[g].add(label)
    matches=defaultdict(list);middle=defaultdict(list)
    counts={};totals=Counter();sets=Counter()
    for k,ps in load(root):
        if k[:2]not in ('BB','BH'):continue
        totals[k[:2]]+=1
        it=t.get(k)or index(ps);s=it['s']
        if norm(SECOND)in s:
            middle[k]=[i for i,p in enumerate(ps,1)if norm(SECOND)in norm(p)]
        if k.startswith('BB')and k!=SEL:
            for label,sq in short_spans(s,indexq).items():
                h,a,b=best_gram(sq,len(words[label]))
                matches[label].append([h,k,where(it,a),b])
        if not all('باب'+w in s for w in GATES):continue
        sets[k[:2]]+=1
        # Test every run starting at gate one, up to 300 letters including the first marker.
        for j,seg in enumerate(s.split('بابالاول')[1:]):
            piece=('بابالاول'+seg)[:300]
            if not all('باب'+w in piece for w in GATES):continue
            pos=s.find(piece)
            counts.setdefault(k,[]).append([where(it,pos),sum(v in piece for v in VALUES),'سبحالله'in s[max(0,pos-30):pos+27]])
    a=actual(norm(src['BB00225'][3]));b=actual(norm(src[LAST][2]))
    return dict(triples=triples,earlier=gap,letter=independent(t),nonoverlapping=edges,distinct12=den,
                before_ring={k:sorted(v,key=lambda z:(-z[0],z[1]))[:8]for k,v in matches.items()},middle=middle,
                gate=dict(documents=totals,five_anywhere=sets,within300=counts,first=a,last=b,
                          total=[i+j for i,j in zip(a,b)],other={k:['باب'+w in t[k]['s']for w in GATES]for k in [FIRST,'BB00478']}))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    opts=ap.parse_args()
    out=main(opts.folder)
    save('other.json',out,opts.write)
    for u in out['triples']:print(u['k'],len(u['blocks']),u['paragraphs'],u['reversed_pairs'])
    print(out['letter'],out['earlier'])
    print(out['gate'])
