"""Recompute the primary and sensitivity studies from their sources without contacting any reader.
Usage: python3 -B replay.py COLLECTION QURAN_JSON NEW_FOLDER
A fresh run uses the *archived* random presentation mask and original judgments.
Every result, including every JSONL record, is compared. Keep the trial directory read only.
"""
from hashlib import sha256
import gzip
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
TRIAL=HERE/'trial'


def read(p):
    return json.loads(p.read_text(encoding="utf8"))


def compare(a,b,byte_changes):
    if a.read_bytes()==b.read_bytes():
        return
    byte_changes.append(str(a.relative_to(TRIAL)))
    if a.suffix=='.gz':
        same=gzip.decompress(a.read_bytes())==gzip.decompress(b.read_bytes())
    elif a.suffix=='.json':
        old,new=read(a),read(b)
        if a.name=='frozen.json':
            old.pop('python')
            new.pop('python')
        # Version, container and input digests may differ. The commands check
        # digests internally. Only ignore these provenance fields at top level.
        for k in ('frozen.json','made from','ratings'):
            if k in old:
                assert k in new
                old.pop(k)
                new.pop(k)
        if a.parent.name in ('k6','k7','k9') and 'files' in old:
            assert sorted(old['files'])==sorted(new['files'])
            old.pop('files')
            new.pop('files')
        same=old==new
    else:
        same=False
    if not same:
        raise ValueError('Replay disagreement at '+str(a))


def replay(collection,quran,out):
    if not __debug__:
        raise RuntimeError('Run with checks enabled')
    assert sha256(quran.read_bytes()).hexdigest()==read(TRIAL/'check-span2/summary.json')['inputs']['quran.json']
    out.mkdir(exist_ok=False)
    work=out/'series'
    sheet=TRIAL/'readings'
    keys=out/'keys1'
    log=out/'outputs.txt'
    byte_changes=[]
    checked=[]

    def compare_file(path,b):
        compare(TRIAL/path,b,byte_changes)
        checked.append(str(path))

    def run(program,*args):
        with log.open('ab') as f:
            subprocess.run([sys.executable,'-B',str(HERE/program),*map(str,args)],cwd=HERE,stdout=f,check=True)

    run('study.py','freeze',work)
    compare_file('frozen.json',work/'frozen.json')
    run('study.py','census',collection,work)
    compare_file('census.json',work/'census.json')
    run('study.py','plant',collection,work)
    compare_file('k7/plant.json',work/'k7/plant.json')
    for k in (7,6,9):
        folder=work/f'k{k}'
        print('rebuilding',k,flush=True)
        for part in range(3):
            run('study.py','fold',collection,work,'--part',part,'--k',k)
        run('study.py','assign',work,'--k',k)
        # Recheck before looking in the omitted texts.
        for path in ('assigned.jsonl.gz','assigned.json'):
            compare_file(f'k{k}/'+path,folder/path)
        run('study.py','open',collection,work,'--k',k)
        run('study.py','test1',work,'--k',k)
        run('study.py','full',collection,work,'--k',k)
        run('verify.py',folder,collection,folder/'audit.json')
        run('robustness.py',folder,collection,folder/'robust.json')
        for f in sorted((TRIAL/f'k{k}').iterdir()):
            rel=str(f.relative_to(TRIAL))
            if rel not in checked and f.name!='outside.json':
                compare_file(rel,folder/f.name)
    print('recreating masked readings from saved mask and immutable ratings',flush=True)
    # Replay the one original assignment. The live CLI uses a fresh mask.
    import packet
    mask=read(TRIAL/'keys1/key.json')['mask']
    packet.run("make",[collection,work,out/'readers1',keys],mask=mask)
    run('packet.py','conclude',work,keys)
    run('packet.py','fix',keys,sheet/'reader-1.csv',sheet/'reader-2.csv')
    run('packet.py','second',keys,out/'readers2')
    run('packet.py','finish',keys,sheet/'meaning.csv',sheet/'next-1.csv',sheet/'next-2.csv')
    run('packet.py','conclude',work,keys)
    for folder in ('keys1','readers1','readers2'):
        for p in sorted((TRIAL/folder).iterdir()):
            compare_file(str(p.relative_to(TRIAL)),out/folder/p.name)
    run('study.py','outside',collection,work,'--ratings',keys/'ratings.json','--quran',quran)
    compare_file('k7/outside.json',work/'k7/outside.json')
    result={'checked':len(checked),'same_bytes':len(checked)-len(byte_changes),
            'different_encoding_or_provenance':byte_changes,'files':checked}
    (out/'checked.json').write_text(json.dumps(result,indent=2)+'\n')
    print(len(checked),'files recomputed,',len(checked)-len(byte_changes),'identical down to the byte')
    if byte_changes:
        print('Equivalent data with encoding or provenance differences:',*byte_changes)


if __name__=='__main__':
    replay(*(Path(a).resolve() for a in sys.argv[1:]))
