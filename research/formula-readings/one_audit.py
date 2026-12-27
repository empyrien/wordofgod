"""Check the denominators and ability to detect positive examples in one_frame.py.
python3 -B one_audit.py RAW OUT
"""
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import redirect_stdout
import io
import sys
from one_frame import frames, form, read, run, write


def example():
    """Two matched constructions and some traps. These are synthetic, not readings."""
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        rows = [
            ('BB99001', 'و ليكتب في واحدا علي كل لوح في كل بيت الله اكبر'),
            ('BH99001', 'و ليكتب في تسعة عشر علي كل لوح'),
            ('AB99001', 'و ليكتب في ونوزده علي كل لوح'),  # extra conjunction
            ('BB99002', 'و ليكتب في واحد علي كل لوح'),
            ('BH99002', 'ثم يضع في الواحد علي كل لوح'),
            ('BB99003', 'ثم يضع في نوزده علي كل لوح'),
            ('BH99003', 'ثم يضع في الواحد علي كل لوح'),
            ('BB99004', 'ثم يضع في تسعة عشر علي كل شيء'),
            ('AB99002', 'و ليكتب في ۱۶ علي كل لوح'),
        ]
        write(d/'records.csv', [
            dict(pin=h, family='BB99003' if h=='BH99003' else h,
                 panel=h[:2], words=len(t.split())) for h,t in rows])
        (d/'forms.tsv').write_text(''.join(
            h+'\t1\t'+'\t'.join(t.split())+'\n' for h,t in rows))
        with redirect_stdout(io.StringIO()):
            run(d,d,d)
        z = read(d/'one-shared.csv')
        assert len(z)==12, z
        assert all(q['other']!='AB99001' for q in z)
        assert not any(q['unit']=='BH99003' and q['other']=='BB99003' for q in z)
        assert {q['width'] for q in z if q['other']=='BB99004'}=={'2'}
        assert {q['value'] for q in z}=={'19','16'}


def check(raw,out):
    example()
    families = defaultdict(list)
    for r in read(raw/'records.csv'):
        if r['panel'] in ('BB','BH','AB'):
            families[r['panel'],r['family']].append((-int(r['words']),r['pin']))
    selected = {min(group)[1] for group in families.values()}
    db = {n:defaultdict(list) for n in (2,3)}
    with (raw/'forms.tsv').open() as src:
        for line in src:
            if line[:7] in selected:
                h,p,*ws=line.rstrip('\n').split('\t')
                frames((h,p),tuple(v for w in ws if (v:=form(w))),db)
    table=[]
    for n in (3,2):
        for panel in ('BB','BH','AB'):
            sites,keys,across=Counter(),Counter(),Counter()
            for fr,rows in db[n].items():
                items=defaultdict(set)
                for h,p,i,j,v in rows:
                    if h.startswith(panel):
                        sites[v]+=1
                        items[v].add(h)
                for v,hits in items.items():
                    keys[v]+=1
                    if len(hits)>1:across[v]+=1
            for v in (1,*range(11,20)):
                table.append(dict(width=n,panel=panel,slot=v,sites=sites[v],
                                  frames=keys[v],repeated_between_families=across[v]))
    write(out/'one-audit.csv',table)
    print([t for t in table if t['slot'] in (1,19)])


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
