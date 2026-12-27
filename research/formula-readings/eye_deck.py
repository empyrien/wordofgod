"""Choose the reader panel without consulting any other transcription.
python3 -B eye_deck.py RAW PUBLISHED OUT PRIVATE
"""
from collections import defaultdict,Counter
from pathlib import Path
from parallel_read import read,write,digest,normalize
import sys,re,html

SEED='27155'
QUESTION="""Read each short Arabic or Persian text as a philologist. The numbers count individual words. Spelling is simplified and unvocalized. A passage may start or end in mid-sentence. Do you see one particular gap inside the words where a group of at least three words seems to have dropped out? Distinguish real interruption to the sense from a strange spelling, a string of names, a short quotation or an abrupt start or ending. An intact passage is possible. Choose the SINGLE most convincing place or ABSTAIN. Give the number of the word immediately before it, at least 4 and at most n-4 for a passage of n words, zero if abstaining. Confidence of a gap H strong, M possible, N abstain. If you can, supply a short conjecture unambiguously marked as such or just '-'. Return one line only for each passage, exactly in the form R01|after_word_number|H/M/N|conjecture or -|brief grammatical reason (English under 20 words). Do not look anything up. Do not use external tools or impose quotas."""


def table(book):
    t=book.read_text()
    for j,s in enumerate(re.findall(r'<tr\b[^>]*>(.*?)</tr>',t,re.S|re.I)):
        z=re.findall(r'<td\b[^>]*>(.*?)</td>',s,re.S|re.I)
        if z:
            key=html.unescape(re.sub('<[^>]*>','',z[0])).strip()
            if re.fullmatch(r'BB[0-9]{5}',key):yield j,key,z


def originals(raw):
    with (raw/'forms.tsv').open()as f:
        for t in f:
            if t[:2]!='BB':continue
            h,p,*w=t.split()
            yield h,int(p),w


def sha(*args):
    return digest('.'.join(map(str,(SEED,)+args)))


def deck(raw,book,out,local):
    mr={r['pin']:r['family']for r in read(raw/'records.csv')if r['panel']=='BB'}
    ids=sorted(set(h for j,h,z in table(book)))
    fixed={mr[h]for h in ids if h in mr}
    cand=defaultdict(list);donors={}
    for h,p,x in originals(raw):
        if h not in mr:continue
        if h in ids:cand[h].append((p,x))
        if 36<=len(x)<=110 and mr[h] not in fixed:
            fam=mr[h]
            if fam in donors and donors[fam][0]<sha('choice',h,p):continue
            z=[normalize(a)for a in x]
            if all(z):donors[fam]=(sha('choice',h,p),h,p,z)
    seen=set();rows=[];blocks=[]
    def take(kind,h,p,z,cut=0):
        blocks.append((sha('index',h,p),dict(pin=h,family=mr[h],p=p,kind=kind,n=len(z),
                       cut=cut,sha256=digest(' '.join(z))),z))
    for h in ids:
        status='';p=n=0
        if h=='BB00615':status='pilot'
        elif h not in mr:status='absent'
        elif mr[h] in seen:status='related'
        else:
            seen.add(mr[h])
            if not cand[h]:status='empty'
            else:
                p,x=min(cand[h],key=lambda t:(-len(t[1]),t[0]))
                z=[normalize(a)for a in x];n=len(z)
                if n<20:status='short'
                elif not all(z):status='damaged'
                else:
                    status='test'
                    take('test',h,p,z)
        rows.append(dict(pin=h,status=status,longest=p,n=n))
    options=sorted(donors,key=lambda v:sha('order',v))[:32]
    assert len(options)==32 and len(options)==len(set(options))
    for j,f in enumerate(options):
        _,h,p,z=donors[f]
        if j<16:
            cut=4+int(sha('cut',h,p),16)%(len(z)-13)
            take('omit',h,p,z[:cut]+z[cut+6:],cut)
        else:take('intact',h,p,z)
    meta=[];text=[]
    for i,(_,r,z)in enumerate(sorted(blocks),1):
        item=f'R{i:02}'
        meta.append(dict(item=item,**r))
        text.append(item+' (n='+str(len(z))+') '+' '.join(str(j)+'='+x for j,x in enumerate(z,1)))
    assert len({q['family']for q in meta})==len(meta)
    assert all(4<=q['cut']<=q['n']-4 for q in meta if q['kind']=='omit')
    write(out/'eye-coverage.csv',rows)
    write(out/'eye-deck.csv',meta)
    for i in range(0,len(text),7):
        (local/f'eye{i//7+1}.txt').write_text(QUESTION+'\n\n'+'\n\n'.join(text[i:i+7])+'\n')
    print('source hash',digest(book.read_text()),'exclusions and panels',Counter(a['status']for a in rows))
    print('passages',len(text),'prompt sizes',[sum(map(len,text[i:i+7]))for i in range(0,len(text),7)])


if __name__=='__main__':deck(*map(Path,sys.argv[1:]))
