"""Written instructions to repeat a phrase in Arabic and Persian, and five pairs."""
import argparse,re,sys
sys.dont_write_bytecode=True
from pathlib import Path
from products import load,save,Counter
from chain import norm,index,where
AR='واحد اثني ثلث اربع خمس ست سبع ثمان تسع عشر'.split()
FA='يك دو سه چهار پنج شش هفت هشت نه ده يازده دوازده سيزده چهارده پانزده شانزده هفده هجده نوزده بيست'.split()
def counts():
    vals={'مرتين':2,'مرةواحدة':1,'مرهواحده':1,'مرةواحده':1,'مرتان':2}
    for n,w in enumerate(FA,1):
        for suffix in ['بار','مرتبه','مرتبة','دفعه']:vals[w+suffix]=n
    for n,w in enumerate(AR,1):
        for stem in [w]+{1:['احد','احدي'],2:['اثنا','اثنتي','اثنتا'],3:['ثلاث'],8:['ثمانية','ثمانى','ثماني']}.get(n,[]):
            for ending in ('','ة','ه'):
                for suffix in ['مرة','مره','مرات']:
                    vals[stem+ending+suffix]=n
                    if n<10:
                        for ten in ['عشر','عشرة','عشره']:vals[stem+ending+ten+suffix]=n+10
    return {norm(k):v for k,v in vals.items()}
D=counts()
PAT=re.compile('|'.join(sorted(D,key=lambda a:(-len(a),a))))
NAMES=[norm(w)for w in ('الملك و الملكوت','العز و الجبروت','القدرة و اللاهوت','القوة و الياقوت','السلطنة و الناسوت')]
def seq(s):
    a=-1
    for w in NAMES:
        a=s.find(w,a+1)
        if a==-1:return False
    return True
def main(root):
    a=[4,4,4,4,3]
    items=[a[i:]+a[:i]for i in range(5)]+[[4]*5,[1,2,3,4,5],[5,4,3,2,1],[19,18,17,16,15],[15,16,17,18,19],[19]*5]
    matches={','.join(map(str,c)):[]for c in items}
    tally=Counter();names={};district={}
    for k,ps in load(root):
        if k[:2]not in ('BB','BH'):continue
        t=index(ps);s=t['s']
        if all(w in s for w in NAMES):
            locations=[where(t,m.start())for m in re.finditer(NAMES[0],s) if seq(s[m.start():m.start()+420])]
            if locations:names[k]=locations
        if 'مر'not in s and 'بار'not in s and 'دفعه'not in s:continue
        m=list(PAT.finditer(s));vals=[D[u[0]]for u in m]
        tally[k[:2]]+=len(vals)
        for i in range(len(vals)-4):
            lo=m[i].start();hi=m[i+4].end()
            if hi-lo>420:continue
            key=','.join(map(str,vals[i:i+5]))
            if key in matches:
                matches[key].append([k,where(t,lo),hi,seq(s[max(0,lo-80):hi+80]),[u[0]for u in m[i:i+5]]])
        if k in ('BB00207','BB00225','BB00275'):
            district[k]=[[where(t,u.start()),u[0],D[u[0]]]for u in m]
    return dict(counts=tally,runs=matches,five=names,details=district)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    out=main(args.folder)
    save('realms.json',out,args.write)
    print({k:len(v)for k,v in out['runs'].items()})
    print(out['runs']['4,4,4,4,3'][:5])
    print(Counter(k[:2]for k in out['five']))
