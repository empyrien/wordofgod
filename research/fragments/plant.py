"""Build a blinded positive control. Pass sample.py, the collection directory,
an empty output directory, and optionally --replay path/to/key.json."""
import argparse
from collections import defaultdict
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import random
import secrets
import sys
sys.dont_write_bytecode = True

def offsets(rng):
    while True:
        a = [rng.randrange(19) for _ in range(5)]
        if all(19 + a[(j+1)%5] - a[j] >= 10 for j in range(5)):
            return a

def generate(sample, folder, seed):
    rng = random.Random(seed)
    keys = {lang:offsets(rng) for lang in ('ar','fa')}
    cases = list(sample.cases(folder))
    covers = {k for k,_,_,_ in cases}
    assert len(covers) == len(cases)
    pool = defaultdict(dict)
    for pin,_,raw in sample.records(folder):
        split = sample.split(pin)
        if split == 0 or pin in sample.EXCLUDED or pin in covers:
            continue
        for n,p in enumerate(sample.paragraphs(raw),1):
            words = sample.normalize(p).split()
            if len(words) < 25:
                continue
            lang = sample.lang(words)
            if lang in keys:
                pool[split,lang].setdefault(pin,[]).append((n,words))
    pins = {k:sorted(v) for k,v in pool.items()}
    donors = {}
    challenge = {}
    for k,i,lang,cover in cases:
        words = list(cover)
        assert len(words) == 570
        used = set()
        refs = []
        for block in range(5):
            for _ in range(10000):
                pin = rng.choice(pins[i,lang])
                if any(r['pin']==pin for r in refs):
                    continue
                n,tokens = rng.choice(pool[i,lang][pin])
                start = rng.randrange(5,len(tokens)-9)
                phrase = tuple(tokens[start:start+5])
                if phrase not in used:
                    break
            else:
                raise RuntimeError('Insufficient distinct donors')
            used.add(phrase)
            refs.append(dict(pin=pin,paragraph=n,start=start+1))
            for t,word in enumerate(phrase):
                words[(5*block+t)*19+keys[lang][t]] = word
        donors[k] = refs
        challenge[k] = words
    return challenge, dict(seed=seed,keys=keys,donors=donors)

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('sample','folder','out','--replay'):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location('sample',args.sample)
    sample = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sample)
    seed = json.loads(args.replay.read_bytes())['seed'] if args.replay else secrets.token_hex(32)
    challenge,key = generate(sample,args.folder,seed)
    args.out.mkdir(mode=0o700,parents=True,exist_ok=True)
    for name,data in [('challenge.json',challenge),('key.json',key)]:
        blob = (json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode()
        with (args.out/name).open('xb') as f:
            f.write(blob)
        print(name,sha256(blob).hexdigest())
