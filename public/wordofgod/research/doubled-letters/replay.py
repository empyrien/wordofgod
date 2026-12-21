"""Replay the submitted search in a scratch folder with a fixed paragraph index."""
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import re
import shutil
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
INDEX = HERE / 'prior.json'
EXCLUDE = set('''doubled-letters day-letters badi-print alphabet-ladder five-modes-rhyme
names-modes-rhyme baha-modes-rhyme persian-modes-rhyme two-names'''.split())
LINK = re.compile(r'id=(B[BH]\d{5})(?:&|&amp;)paragraph=(\d+)')


def reconstruct(root):
    """Build a compatible list from the research directory at 504107f."""
    first, second = set(), {('BB00090', 18), ('BB00090', 19)}
    for path in root.rglob('*'):
        if (not path.is_file() or path.suffix not in ('.md', '.csv')
                or path.relative_to(root).parts[0] in EXCLUDE):
            continue
        links = {(p,int(n)) for p,n in LINK.findall(path.read_text(encoding='utf-8',errors='ignore'))}
        if path.relative_to(root).parts[0] != 'article-rule':
            first.update(links)
        second.update(links)
    if not first <= second:
        raise ValueError('Stage 2 does not include all of stage 1')
    grouped = defaultdict(list)
    for p,n in sorted(first):
        grouped[p].append(n)
    return dict(stage1=dict(grouped), additional=sorted(second-first))


def masks():
    snapshot = json.loads(INDEX.read_text(encoding='utf-8'))
    first = {(pin,k) for pin,ns in snapshot['stage1'].items() for k in ns}
    second = first | {(pin,k) for pin,k in snapshot['additional']}
    if (len(first),len(second)) != (16008,16017):
        raise ValueError('Unexpected prior index size')
    return first,second


def replay(folder):
    # Load sibling modules explicitly before their helpers extend sys.path.
    # In particular, article-rule also has a stage2.py.
    sys.path.insert(0,str(HERE))
    import stage2
    sys.path.insert(0,str(HERE))
    import doubled, make_kit, census, score
    first,second = masks()
    doubled.seen_places = lambda: first
    stage2.seen_set = lambda: second
    failures = []
    with TemporaryDirectory() as dest:
        tmp = Path(dest)
        for mod in (doubled,stage2,make_kit,census,score):
            if Path(mod.__file__).resolve().parent != HERE:
                raise RuntimeError(f'Unexpected module path for {mod.__name__}')
            mod.HERE = tmp
        with redirect_stdout(StringIO()):
            doubled.main(folder)
            stage2.main(folder)
            make_kit.main(folder)
            census.main()
            # The supplied judgments must be paired with the original kit.
            for file in ['reader-key.json','stage2-votes.csv']:
                if (tmp/file).read_bytes() != (HERE/file).read_bytes():
                    raise ValueError(f'Changed reader input in {file}. Do not reuse ratings.')
            for file in ['readings.csv','stage2-readings.csv']:
                shutil.copyfile(HERE/file,tmp/file)
            score.main()
        for name in ['votes.csv','named.csv','search.json','lexicon.json','stage2-votes.csv',
                     'stage2.json','reader-key.json','reader-items.md','census.csv','census.json','result.json']:
            same = (HERE/name).read_bytes() == (tmp/name).read_bytes()
            print(name, 'identical' if same else 'DIFFERS')
            if not same:
                failures.append(name)
    if failures:
        raise SystemExit('Differences in '+', '.join(failures))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('collection',type=Path,nargs='?')
    p.add_argument('--check-prior',type=Path,metavar='RESEARCH_AT_504107F')
    args=p.parse_args()
    if args.check_prior:
        if json.loads(json.dumps(reconstruct(args.check_prior)))!=json.loads(INDEX.read_text()):
            raise SystemExit('Research directory does not yield the archived exclusions.')
        print('Prior index matches the reconstructed exclusions.')
    if args.collection:
        replay(args.collection)
    elif not args.check_prior:
        p.error('Provide the PI collection or --check-prior.')
