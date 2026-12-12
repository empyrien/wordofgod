"""Test the proposed locations of the two ring sayings and both immediate continuations."""
from pathlib import Path
from difflib import SequenceMatcher
import sys, argparse,re
sys.dont_write_bytecode=True
from chain import index,norm,best_gram,short_spans,where,count
from products import save,load,normalize,Counter,defaultdict
FIRST='BB00080';LAST='BB00275';SEL='BB00525';FRAME='BH00008';ESW='BH00005'
OPEN='انك انت و اعداد الواحد الاول'
SECOND='و كل ما يحصي الله جل جلاله'
TAIL='ما جعل الله الا كخاتم في يدي من يظهره الله جل ذكره يقلب كيف يشاء انه لهو المهيمن المتعال'
WILL='يقلب كيف يشاء'
FULL='انه لهو المهيمن المتعال'
PROBES=[OPEN,SECOND,TAIL,OPEN+' '+SECOND+' '+TAIL,'كخاتم في يدي من يظهره الله',
        'خاتم في يدي من يظهره الله', 'انك انت و اعداد واحد الاول','رفع البيان','رفع القران',
        'دفع البيان','دفع القران','فلتوفن','فلتعرفن','بمثل ما قد رايتم','ما جعل الله الا',
        'استجملت بجمال فردانيته','استعظمت بعظمة صمدانيته','استسلطت بسلطنة ازليته']
TURN=[WILL+' '+w for w in ('لما يشاء بما يشاء','بما يشاء لما يشاء')]
PAT=re.compile('خاتمة|خاتما|خاتم|خواتم')
def align(query,part):
    result=[]
    for kind,a,b,c,d in SequenceMatcher(None,query,part,autojunk=False).get_opcodes():
        if kind!='equal':result.append([a,b,c,d,query[a:b],part[c:d]])
    return result

def main(root):
    selected=dict(load(root,[FIRST,LAST,SEL,FRAME,ESW]))
    queries={str(i):norm(p)for i,p in enumerate(selected[SEL],1)}
    f=norm(selected[FRAME][109])
    s=f.index('انكانتواعداد')
    e=f.index('المهيمنالمتعال',s)+len('المهيمنالمتعال')
    queries['address']=f[s:e]
    queries['both']=norm(' '.join(selected[SEL]))
    queries['joined']=norm('خاتم في يدي من يظهره الله جل ذكره '+TURN[0]+' '+FULL)
    grams=defaultdict(set);den=Counter()
    for k,s in queries.items():
        pieces={s[i:i+12]for i in range(len(s)-11)}
        den[k]=len(pieces)
        for h in pieces:grams[h].add(k)
    scores=defaultdict(list);controls={};detail={}
    tally=defaultdict(Counter);spans=defaultdict(list)
    targets=[*TURN,*(w+' '+FULL for w in TURN),
             *(w+' انه هو المهيمن المتعال'for w in TURN),
             'خاتم في يدي من يظهره الله','خاتم في يدي من يظهره الله جل ذكره',
             'خاتم في يدي من يظهره الله جل ذكره '+WILL]
    for k,p in load(root):
        if k[:2]not in ('BB','BH'):continue
        t=index(p);raw=t['s'];a=k[:2]
        tally[a]['docs']+=1
        for key,sq in short_spans(raw,grams).items():
            sz,i,j=best_gram(sq,len(queries[key]))
            scores[key].append([sz,k,where(t,i),j])
        for label in targets:
            for v in count(raw,norm(label)):spans[label].append([k,where(t,v)])
        rings=list(PAT.finditer(raw))
        if rings:
            tally[a]['forms']+=len(rings);tally[a]['documents_with_forms']+=1
            for m in rings:
                item=where(t,m.start())
                word=item[1]-1
                window=''.join(t['words'][max(0,word-10):word+11])
                terms=[q for q in ('من يظهره الله','يقلب','يدي','البيان','الواحد الاول')if norm(q)in window]
                if terms:tally[a]['near_'+str(len(terms))]+=1
                if 'يدي'in terms or 'من يظهره الله'in terms or 'يقلب'in terms:
                    controls.setdefault(k,[]).append([item,m[0],terms])
        if k in [FIRST,LAST,SEL,FRAME,ESW,'BB00224']:
            detail[k]={q:[where(t,j)for j in count(raw,norm(q))]for q in PROBES}
    scores={k:sorted(v,key=lambda z:(-z[0],z[1]))[:12]for k,v in scores.items()}
    d=index(selected[FIRST])
    start=next(i for i,j in enumerate(d['pars'])if j==15)
    left=d['pos'][max(0,start-1000)];right=d['pos'][start]
    trial=[]
    for key in ('1','2'):
        q=queries[key]
        hits=short_spans(d['s'][left:right],grams)[key]
        sz,i,j=best_gram(hits,len(q))
        trial.append(dict(hits=sz,den=den[key],passes=4*sz>=3*den[key],
                          start=where(d,i+left),end=where(d,j+left-1)))
    ed=[]
    for key,source in [('1',FIRST),('2',FIRST),('3',FIRST),('both',FIRST),('address',LAST)]:
        q=queries[key];t=index(selected[source])
        best=next(r for r in scores[key]if r[1]==source)
        a,b=best[2][0],best[3]
        ed.append(dict(key=key,source=source,start=a,stop=b,differences=align(q,t['s'][a:b])))
    return dict(first_word_paragraph15=start+1,den=den,scores=scores,observed=tally,candidates=controls,probes=detail,
                turns=spans,preceding=trial,changes=ed)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    data=main(args.folder)
    save('rings.json',data,args.write)
    print(data['preceding'])
    for k,v in data['scores'].items():print(k,data['den'][k],[(n,p)for n,p,*rest in v[:6]])
    print(list(data['candidates']))
