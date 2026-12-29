"""Synthetic tests only; run with python3 -B -m unittest test_scan."""
import csv
import itertools
import random
import subprocess
import sys
import tempfile
import unittest
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
import cards

HERE = Path(__file__).resolve().parent
EXCLUDE = {'BH00002', 'BH00012', 'BH00031', 'BH10307'}


def reference_trace(a, i, b, j):
    first = i
    jumps = []
    while True:
        matched = next((k for k, (x, y) in enumerate(zip(a[i:], b[j:]))
                        if x != y), min(len(a)-i, len(b)-j))
        i, j = i+matched, j+matched
        if len(a)-i < 2 or len(b)-j < 3:
            return jumps, i-first, 'boundary'
        returns = [k for k in range(j+1, min(j+9, len(b)-1))
                   if b[k:k+2] == a[i:i+2]]
        if len(returns) != 1:
            return jumps, i-first, 'several_returns' if returns else 'no_return'
        r = returns[0]
        if b[r-1] == a[i-1]:
            return jumps, i-first, 'shared_end'
        departures = [k for k in range(max(2, r-8), r)
                      if b[k-2:k] == a[i-2:i]]
        if departures != [j]:
            return jumps, i-first, 'several_departures'
        jumps.append((j, r-j))
        j = r


def reference(records):
    positions = defaultdict(list)
    paragraphs = {}
    work_count = 0
    for pin, family, paras in records:
        if pin != family or pin in EXCLUDE:
            continue
        work_count += 1
        for number, words in enumerate(paras, 1):
            paragraphs[pin, number] = words
            for i in range(len(words)-2):
                positions[tuple(words[i:i+3])].append((pin, number, i))
    paths, flow, stops = [], defaultdict(Counter), defaultdict(Counter)
    excluded = [len(v) for v in positions.values() if len(v) > 128]
    for occurrences in positions.values():
        if len(occurrences) > 128:
            continue
        for (ref, rp, ri), (tar, tp, ti) in itertools.product(occurrences, repeat=2):
            if ref == tar:
                continue
            a, b = paragraphs[ref, rp], paragraphs[tar, tp]
            panel = ref[:2], tar[:2]
            c = flow[panel]
            c['directed_pairs'] += 1
            if ri and ti and a[ri-1] == b[ti-1]:
                c['inside_match'] += 1
                continue
            c['starts'] += 1
            jumps, shared, stop = reference_trace(a, ri, b, ti)
            stops[panel + (len(jumps), stop)]['starts'] += 1
            for k in range(1, min(3, len(jumps))+1):
                c[f'ge{k}'] += 1
            if len(jumps) >= 3 and sum(n for _, n in jumps[:3]) >= 6:
                c['eligible'] += 1
                spans = ','.join(f'{start+1}:{length}' for start, length in jumps)
                paths.append((ref, rp, ri+1, tar, tp, ti+1, shared, stop, spans))
    funnel = [key + tuple(c[name] for name in ('directed_pairs', 'inside_match',
              'starts', 'ge1', 'ge2', 'ge3', 'eligible')) for key, c in flow.items()]
    endings = [key + (c['starts'],) for key, c in stops.items()]
    inventory = [(work_count, len(paragraphs), sum(map(len, positions.values())),
                  len(positions), len(excluded), sum(excluded))]
    return dict(paths=paths, funnel=funnel, stops=endings, inventory=inventory)


class ScannerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        cls.exe = cls.root/'scan'
        subprocess.run(['c++', '-std=c++17', '-O2', str(HERE/'scan.cpp'),
                        '-o', str(cls.exe)], check=True)

    def compare(self, records):
        with tempfile.TemporaryDirectory(dir=self.root) as directory:
            d = Path(directory)
            with (d/'records.tsv').open('w') as f:
                for pin, family, paras in records:
                    words = list(itertools.chain.from_iterable(paras))
                    ends = list(itertools.accumulate(map(len, paras)))
                    print(pin, family, 'ar', 0, len(paras), *ends, len(words), *words, file=f)
            subprocess.run([str(self.exe), str(d/'records.tsv'), str(d)], check=True)
            want = reference(records)
            results = {}
            for name, expected in want.items():
                with (d/f'{name}.tsv').open() as f:
                    actual = list(csv.reader(f, delimiter='\t'))[1:]
                normalized = [tuple(int(x) if x.isdigit() else x for x in row) for row in actual]
                self.assertEqual(Counter(normalized), Counter(expected), name)
                results[name] = normalized
            return results

    def test_artificial_arabic(self):
        # Artificial interleaving of genuine Arabic phrases, not a source quotation.
        anchors = ['سبحان الله العظيم', 'الحمد لله', 'رب العالمين', 'الرحمن الرحيم']
        inserts = ['إني أسألك', 'من فضلك', 'رحمة واسعة']
        ref = ' '.join(anchors).split()
        target = ' '.join([s for pair in zip(anchors, inserts) for s in pair] + anchors[-1:]).split()
        vocab = {w: n for n, w in enumerate(dict.fromkeys(ref+target), 1)}
        records = [('BB1', 'BB1', [[vocab[w] for w in ref]]),
                   ('BH1', 'BH1', [[vocab[w] for w in target]])]
        result = self.compare(records)
        row = next(r for r in result['paths'] if r[0] == 'BB1' and r[2] == 1 and r[3] == 'BH1')
        self.assertEqual(row[6:], (9, 'boundary', '4:2,8:2,12:2'))
        chunks = cards.gaps({'gaps': row[-1]})
        modes = dict(cards.alternatives(chunks, target, 'artificial'))
        self.assertEqual(cards.read(target, modes['inserts']), ' '.join(inserts))
        self.assertEqual(cards.read(target, modes['reverse']), ' '.join(inserts[::-1]))
        self.assertEqual([target[i] for i in modes['inserts']], 'إني أسألك من فضلك رحمة واسعة'.split())

    def test_edges(self):
        a = list(range(1, 10))
        examples = [([1,2,3,99,4,5,4,5], 'several_returns', 0),
                    ([1,2,3,99,3,4,5], 'shared_end', 0),
                    ([1,2,3,99,2,3,98,4,5], 'several_departures', 0),
                    ([1,2,3]+[99]*8+[4,5], 'boundary', 1),
                    ([1,2,3]+[99]*9+[4,5], 'no_return', 0),
                    ([1,2,3,99,4], 'boundary', 0),
                    ([1,2,3,99,4,5,98,6,7,97,8,9], 'boundary', 3)]
        for b, expected, count in examples:
            with self.subTest(b=b):
                jumps, _, stop = reference_trace(a, 0, b, 0)
                self.assertEqual((len(jumps), stop), (count, expected))
                result = self.compare([('BB1','BB1',[a]), ('BH1','BH1',[b])])
                self.assertIn(('BB','BH',count,expected,1), result['stops'])
        self.compare([('BB1','BB1',[a[:5], a[5:]]), ('BH1','BH1',[a]),
                      ('BH00002','BH00002',[a]), ('BH2','BH1',[a])])
        for count in (128,129):
            with self.subTest(occurrences=count):
                self.compare([('BB1','BB1',[[1,2,3]]*(count-1)), ('BH1','BH1',[[1,2,3]])])

    def test_random(self):
        rng = random.Random(4121)
        records = []
        for n in range(50):
            base = [rng.randrange(1, 13) for _ in range(rng.randint(8, 25))]
            target = base[:3]
            for i in range(3, len(base), 2):
                target.extend(rng.randrange(1, 13) for _ in range(rng.randrange(10)))
                target.extend(base[i:i+2])
            noise = [rng.randrange(1, 13) for _ in range(5)]
            records.extend([(f'BB{n}',f'BB{n}',[base, noise]),
                            (f'BH{n}',f'BH{n}',[noise+target, base[::-1]])])
        self.compare(records)


if __name__ == '__main__':
    unittest.main()
