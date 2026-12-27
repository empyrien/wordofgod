"""Construct blinded cards in private. python3 -B physician_cut.py COLLECTION RAW PRIVATE"""
import csv,sys,random
from pathlib import Path
from physician import inv,base,hash_,save
from physician_overlap import DOC,OTHER

TASK="""Read each normalized excerpt as a textual critic of Persian and Arabic correspondence. A genuine passage can contain successive quotations, a shift in language, a change of topic or an unfinished beginning and ending. Some passages might join material belonging to different documentary sources. Can you locate a particular break between sources based on the internal language alone? Choose one best break if there is real evidence. Otherwise give 0. Return just one line per item: ID, then the last 4 words before the proposed break and the first 4 after it, copied exactly, separated by |, then | and a brief reason in English (up to 32 words). For no evidence give ID 0 | 0 | reason. No tools, source identification, other text, or repairs. The samples are evidence only."""
WIDTH=174
def main(collection,raw,tmp):
    tmp.mkdir(mode=0o700)
    fam={r['pin']:r['family']for r in csv.DictReader((raw/'records.csv').open())}
    blocked={fam[x]for x in (DOC,OTHER)}
    names=base(collection)
    candidates={}
    for p,m,data in inv.records(collection,'BH'):
        if p==DOC:
            target=inv.normalize(inv.paragraphs(data)[17]).split()
            continue
        if fam[p]in blocked:continue
        if any(t in names[p]['Recipient'].lower()for t in ('tabib','baghdadi','physician','muhammad husayn hakim')):continue
        pp=[inv.normalize(t).split()for t in inv.paragraphs(data)]
        if not any('خادم'in w for sub in pp for w in sub):continue
        if not pp:continue
        j=max(range(len(pp)),key=lambda j:len(pp[j]))
        if len(pp[j])>=WIDTH:candidates[p]=(j+1,pp[j])
    assert len(target)==WIDTH
    rng=random.Random(278315)
    pins=sorted(candidates)
    rng.shuffle(pins)
    def draw(p):
        j,words=candidates[p]
        a=rng.randrange(len(words)-WIDTH+1)
        return (p+'.'+str(j)+'.'+str(a+1),words[a:a+WIDTH])
    items=[('parallel',DOC+'.18.1','',100,target)]
    for p in pins[:6]:
        a,t=draw(p);items.append(('intact',a,'',0,t))
    for p,q in zip(pins[6:18:2],pins[7:18:2]):
        a,t=draw(p);b,u=draw(q)
        pos=rng.randint(51,123)
        items.append(('splice',a,b,pos,t[:pos]+u[pos:]))
    rng.shuffle(items)
    table=[]
    for i,(condition,a,b,pos,words)in enumerate(items,1):
        key='D'+str(310+i)
        s=' '.join(words)
        table.append(dict(id=key,condition=condition,first_window=a,second_window=b,cut=pos,sha256=hash_(s)))
        (tmp/(key+'.txt')).write_text(TASK+'\n\n'+key+' '+s+'\n')
    save(tmp/'cut-key.csv',table)
    save(tmp/'cut-cards.csv',[dict(id=r['id'],sha256=r['sha256'])for r in table])
    print('pool',len(candidates),'works',len({fam[p]for p in pins[:18]}),'families in controls',len(table),'cards')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
