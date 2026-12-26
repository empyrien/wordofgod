"""Rebuild and compare the two directional searches without downloading any data.
python3 -B replay.py BASE NEWER PREPARED DOCS FURTHER OUTPUT [WEB_DIRECTORY]
"""
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
MORE = HERE.parent/'long-additions'
LESS = HERE.parent/'return-of-titles'


def verify(old, new):
    def files(d):
        return sorted(x.relative_to(d) for x in d.rglob('*') if x.is_file())
    names = files(old)
    if old.name=="yusuf" and not (new/"online.json").exists():
        print("Optional comparison of web pages skipped", flush=True)
        names.remove(Path("online.json"))
    if not names or names != files(new):
        raise ValueError(f'File list changed for {new}')
    for name in names:
        if (old/name).read_text('utf8') != (new/name).read_text('utf8'):
            raise ValueError(f'Difference at {new/name}')
    print('Matched', new.name, len(names), 'files', flush=True)
    return len(names)


def main(base, newer, raw, docs, extra, out, web=None):
    if not __debug__:
        raise SystemExit('Run without -O')
    out.mkdir(parents=True)
    count = 0

    def run(folder, script, target, *args, tail=()):
        nonlocal count
        subprocess.run([sys.executable,'-B',folder/(script+'.py'),*args,out/target,*tail], check=True)
        count += verify(folder/target, out/target)

    run(MORE,'scan','screen', raw, docs)
    run(MORE,'compare','comparison', raw, docs, out/'screen')
    run(MORE,'focus','focus', raw, docs, out/'screen')
    run(MORE,'current','current', base, newer, raw, docs, out/'screen')
    run(LESS,'forecast','forecast', raw)
    run(LESS,'test','joined', raw, docs)
    run(LESS,'check','checked', raw, docs)
    run(LESS,'further','further', raw, docs, extra)
    run(LESS,'asr','asr', raw, extra)
    run(LESS,'yusuf','yusuf', base, newer, extra, tail=[web] if web else [])
    packet=HERE.parent/'letter-packet'
    run(packet,'packet','matches', raw, docs, extra)
    run(packet,'order','order', base, docs)
    run(packet,'requests_test','requests', raw, docs, out/'matches')
    print('Compared',count,'files. Image readings and judgments require separate review.')


if __name__=='__main__':
    main(*(Path(p).resolve() for p in sys.argv[1:]))
