"""Replay the completed comparisons. Never calls AI or retrieves external files.
python3 -B replay.py BASE LATER RAW DOCS MORE NEW_OUT [PARALLELISM]
Prepare RAW with catalog.csv and supply the checked DOCS and MORE directories.
"""
import csv,sys,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parent


def compare(name,out):
    a,b=HERE/name,out/name
    files=lambda d:sorted(p.relative_to(d) for p in d.rglob('*') if p.is_file())
    expected=files(a)
    assert expected and files(b)==expected,name
    for p in expected:
        assert (a/p).read_text()==(b/p).read_text(),(name,p)
    print(name,len(expected),'compared',flush=True)
    return len(expected)


def confirm_order(raw,docs):
    # Documentary verification after the blind reading. No permissive name search.
    import re
    from each import scan,U
    source=scan.typed_words(docs/'typed44.docx')
    i=16412
    assert source[i][1:]==(70,1208)
    short=''.join(t for t,n,k in source[i-42:i+44])
    names=['شاهخليلالله','محمدهاشم','استادعلياكبر']
    p={int(n):[U.letters(w) for w in words] for l in (raw/'forms.tsv').open()
       if l.startswith('BH00139\t') for h,n,*words in [l.split()]}
    body={k:''.join(w) for k,w in p.items()}
    for t in [short,body[31]]:
        positions=[t.index(k) for k in names]+[t.index('مخصوصهريكلوح')]
        assert positions==sorted(positions)
    headings=[(j,m[1]) for j in range(32,47)
              if (m:=re.fullmatch('و?هذامانزللجناب(.+)عليهبهاءالله',body[j]))]
    assert headings==list(zip([32,40,44],names))
    assert 'ياخليل' in body[34] and 'ياخليل' in body[38]
    assert 'محمدهاشم' not in body[42]+body[43]
    assert 'ياعليقبلاكبر' in body[46]
    assert body[46].endswith('انتهيللهالحمد') and body[47].startswith('اساميمذكوره')
    assert 'وجوداستللهالحمداساميمذكوره' in short
    print('The short list matches all three headings in order. Both returns to the letter checked.')


def check_references(base,raw,docs):
    """Check the catalogue pointers and digital anchors, independently of the page readings."""
    import re
    import zipfile
    from xml.etree import ElementTree
    from each import U
    from stress import files,inv

    with (raw/'catalog.csv').open(encoding='utf-8-sig',newline='') as src:
        row,=[r for r in csv.DictReader(src) if r['PIN']=='BH00139']
    refs=re.findall(r'frh\.pdf#page=(\d+)">FRH\.([0-9-]+)x',row['Publications'])
    assert refs==[('42','044-047'),('180','182-183')],refs

    raw_text=next(b for f,b in files(base,'original-2.tar',False) if f=='BH00139.txt')
    ps=inv.paragraphs(raw_text)
    assert [int(n) for n in re.findall(r'\d+',ps[30])]==[26]
    assert len(ps)==54
    q={k:U.letters(t) for k,t in enumerate(ps,1)}
    assert [q[k] for k in (33,41,45)]==['هوالناطقبالحق','هوالسامعالمجيب','هوالناطقفيملكوتالبيان']
    assert q[39].endswith('كتابهالمبين') and q[43].endswith('الغفورالكريم')
    assert q[46].endswith('ربالعالمينانتهيللهالحمد') and q[47].startswith('اساميمذكورهمعاهلفاران')
    assert q[54].endswith('وربالكرسيالرفيع')

    # Word preparation omits numerals. Read the two dates before that step.
    with zipfile.ZipFile(docs/'typed44.docx') as doc:
        root=ElementTree.fromstring(doc.read('word/document.xml'))
    t=''.join(n.text or '' for n in root.iter() if n.tag.endswith('}t'))
    s=''.join(str(int(c)) if c.isdecimal() else U.letters(c) for c in t)
    episode='يوماربعا26رجبچهارساعت'
    closing=q[54][-16:]+'خادمفي28شهررجب1305'
    assert s.count(episode)==s.count(closing)==1
    assert s.index(episode)<s.index('مخصوصهريكلوح',s.index(episode))<s.index(closing)
    assert 'جوانروحاني' in s.split(closing)[1][:40]
    print('Both FRH catalogue ranges, invocations, endings and two typed dates checked.')


def independent():
    # Independent count of agreements with the presented options.
    def table(p):
        with (HERE/p).open() as f:return list(csv.DictReader(f))
    offers={(r['judge'],r['option']):r['block'] for r in table('challenge/options.csv')}
    records=table('challenge/bank.csv')
    assert len(records)==len(offers)==80
    for judge in 'EF':
        got={r['trial']:r for r in table('judgments/'+judge+'.csv')}
        seen=[r for r in records if r['judge']==judge]
        pool={v for (j,o),v in offers.items() if j==judge}
        assert len(seen)==len(pool)==len(got)==40
        assert sum(r['block'] in pool for r in seen)==30
        true,false,missing,hits=0,0,0,0
        for r in seen:
            prediction=got[r['trial']]
            selected=offers[judge,prediction['choice']]
            assert selected==r['picked'] and prediction['accept']==r['accept']
            hits+=selected==r['block']
            if prediction['accept']=='1':
                true+=selected==r['block']
                false+=selected!=r['block']
                missing+=r['block'] not in pool
        assert (true,false,missing,hits)==(4,11 if judge=='E' else 8,3,6)
    rows=table('ordered/positions.csv')
    assert {r['host'] for r in rows if int(r['excess'])>=200 and
            r['agreed']=='1' and not int(r['excluded'])}=={'BH00139'}
    target=next(r for r in rows if r['host']=='BH00139')
    assert target['key']=='42536e88bf'
    sample=[r for r in table('stress/units.csv') if r['host']==target['host']]
    assert len(sample)==3 and sum(int(r['tokens']) for r in sample)==606
    print('Reader choices, absent items and new eligible group checked.',flush=True)


def main(base,newer,raw,docs,more,out,limit=1):
    opts={'cases': ('examples',raw),
          'ranks': ('score',raw,out/'cases'),
          'reading': ('reading','score',raw,HERE/'judgments'),
          'challenge': ('challenge','score',raw,HERE/'judgments'),
          'joins': ('joins',raw,docs,more),
          'relatives': ('relatives',raw,docs,more),
          'ordered': ('each','test',docs,more,raw,HERE/'forecasts'),
          'stress': ('stress',docs,more,raw,base,newer)}
    def run(name):
        script,*params=opts[name]
        call=[sys.executable,'-B',str(HERE/(script+'.py')),*map(str,params),str(out/name)]
        subprocess.run(call,check=True,stdout=subprocess.DEVNULL)
        return compare(name,out)
    out.mkdir()
    total=run('cases')
    with ThreadPoolExecutor(max_workers=limit) as workers:
        total+=sum(workers.map(run,list(opts)[1:]))
    independent()
    confirm_order(raw,docs)
    check_references(base,raw,docs)
    print(total,'reproduced text files. Recorded reader decisions and scans require separate review.')


if __name__=='__main__':
    if not __debug__:raise ValueError('Use assertions')
    assert len(sys.argv) in (7,8)
    main(*(Path(p).resolve() for p in sys.argv[1:7]),int(sys.argv[7]) if len(sys.argv)>7 else 1)
