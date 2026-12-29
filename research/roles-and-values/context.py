#!/usr/bin/env python3
"""AB-only exact-surface contextual grammatical affinities (not POS tags).

python3 context.py PREPARED_DIR OUTPUT_DIR
Uses forms-index spelling and AB record sequence/boundary fields only.
No values, texts from other record IDs, embeddings, or outside labels enter.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path

# Grammar-driven anchor definitions; evaluate family-by-family. Each entry is
# (orientation, one-token direction, exact normalized cue forms).
RULES = {
    'ar': {
        'prep': ('N', 1, 'في الي عن علي'),
        'spatial': ('N', 1, 'بين تحت فوق عند لدي دون'),
        'vocative': ('N', 1, 'يا ايها ايتها'),
        'aspect': ('V', 1, 'قد لقد'),
        'negative': ('V', 1, 'لم لن'),
        'future': ('V', 1, 'سوف'),
    },
    'fa': {
        'prep': ('N', 1, 'از در به بر با براي'),
        'determiner': ('N', 1, 'اين ان هر يك'),
        'object': ('N', -1, 'را'),
        'future': ('V', 1, 'خواهد خواهند خواهيد خواهي خواهيم'),
        'modal': ('V', 1, 'توان نتوان'),
        'clause_close': ('V', -1, 'ولي زيرا لهذا والا'),
    },
}
# Grammatical words that occasionally occupy these surface slots are excluded
# from candidates as an openly incomplete, exact-spelling cue/particle list.
OTHER = {
    'ar': set('و ف ثم او بل لكن ولكن ان انا نحن انت انتم هو هي هم هن هذا هذه ذلك تلك هؤلاء اولئك الذي التي الذين اللواتي من ما لا الا لم لن سوف قد لقد يا ايها ايتها كل بعض اذا اذ حيث حتي هل غير انما'.split()),
    'fa': set('و يا ولي ليكن اما كه از در به بر با براي را تا هر يك اين ان اينكه انكه اگر چون چرا چه كه من ما تو او شما ايشان انان اينان هم نيز نه بلي زيرا لهذا والا خود خويش چنين چنان چند هرچه'.split()),
}
for lan, rules in RULES.items():
    for _, _, forms in rules.values():
        OTHER[lan].update(forms.split())


def read_forms(folder):
    words = {}
    with (folder / 'forms-index.tsv').open(encoding='utf-8') as handle:
        for line in handle:
            key, _, form = line.rstrip('\n').split('\t', 2)
            words[int(key)] = form
    return words


def records(folder, words):
    with (folder / 'records.tsv').open(encoding='utf-8') as handle:
        for line in handle:
            if not line.startswith('AB'):
                continue
            rec, group, lan, _, count, *rest = line.split()
            if lan not in RULES:
                continue
            count = int(count)
            ends = list(map(int, rest[:count]))
            total = int(rest[count])
            tokens = rest[count + 1:]
            assert len(tokens) == total and ends[-1] == total
            assert rec == group and group.startswith('AB')
            start = 0
            segments = []
            for end in ends:
                assert start <= end
                segments.append([words[int(key)] for key in tokens[start:end]])
                start = end
            # All slices of an AB record are allocated to one side.
            split = int.from_bytes(sha256(group.encode()).digest()[:8], 'big') % 5 == 0
            yield rec, lan, 'test' if split else 'train', segments


def make_cues(lan):
    result = defaultdict(list)
    for family, (_, direction, forms) in RULES[lan].items():
        for form in forms.split():
            result[form].append((family, direction))
    return result


CUES = {lan: make_cues(lan) for lan in RULES}


def events(lan, segment):
    """Return at most one event per (target position, family)."""
    hits = set()
    cues = CUES[lan]
    for index, token in enumerate(segment):
        for family, direction in cues.get(token, ()):
            target = index + direction
            if 0 <= target < len(segment) and segment[target] not in OTHER[lan]:
                hits.add((target, family))
    return sorted(hits)


class Counts:
    def __init__(self):
        self.tokens = Counter()
        self.hits = defaultdict(Counter)
        self.docs = defaultdict(lambda: {'N': set(), 'V': set()})
        self.family_totals = Counter()
        self.records = 0
        self.duplicates = 0
        self.duplicate_tokens = 0



def profile(lan, word, counts, omit=None):
    families = {family: cls for family, (cls, _, _) in RULES[lan].items() if family != omit}
    total_tokens = counts.total
    n = counts.tokens[word]
    stats = {}
    for cls in ('N', 'V'):
        group = [f for f in families if families[f] == cls]
        support = sum(counts.hits.get(word, {}).get(f, 0) for f in group)
        base = sum(counts.family_totals[f] for f in group) / total_tokens
        represented = [f for f in group if counts.hits.get(word, {}).get(f, 0)]
        # Document support is exact when no family is omitted. For family
        # holding, recompute document sets by construction (see collect()).
        docs = len(counts.docs.get(word, {}).get(cls, ()))
        lift = (support + 8 * base) / (n + 8) / base if base else 0.0
        stats[cls] = dict(support=support, docs=docs, lift=lift, families=represented)
    a, b = sorted(stats, key=lambda cl: stats[cl]['lift'], reverse=True)
    top, other = stats[a], stats[b]
    conflict = other['support'] >= 3 and other['docs'] >= 3 and other['lift'] >= 1.5
    ratio = top['lift'] / other['lift'] if other['lift'] else float('inf')
    enough = top['support'] >= 5 and top['docs'] >= 3 and (len(top['families']) >= 2 or top['docs'] >= 5)
    decided = word not in OTHER[lan] and enough and top['lift'] >= 1.5 and ratio >= 4 and not conflict
    return (a if decided else '?'), stats, ('opposition' if conflict else 'insufficient') if not decided else ''


def predict(lan, counts):
    return {word: profile(lan, word, counts) for word in counts.tokens}


def fraction(n, d):
    return round(n / d, 5) if d else None


def collect(folder, words, lang, split, omitted=None, exclude=None):
    data = Counts()
    for rec, lan, side, segments in records(folder, words):
        if lan != lang or side != split:
            continue
        data.records += 1
        for segment in segments:
            if exclude is not None and tuple(segment) in exclude:
                data.duplicates += 1
                data.duplicate_tokens += len(segment)
                continue
            data.tokens.update(segment)
            for target, family in events(lan, segment):
                if family == omitted:
                    continue
                word = segment[target]
                data.hits[word][family] += 1
                data.family_totals[family] += 1
                data.docs[word][RULES[lan][family][0]].add(rec)
    data.total = sum(data.tokens.values())
    return data


def evaluate(lan, prediction, held):
    eval = {family: Counter() for family in RULES[lan]}
    labels = Counter(); types = Counter()
    for word, count in held.tokens.items():
        label = prediction.get(word, ('?',))[0]
        labels[label] += count
        types[label] += 1
        for family, hits in held.hits.get(word, {}).items():
            eval[family][label] += hits
    tests = {}
    for family, hits in eval.items():
        goal = RULES[lan][family][0]
        total = sum(hits.values()); covered = sum(hits[c] for c in ('N', 'V'))
        tests[family] = {'N': hits['N'], 'V': hits['V'], 'abstain': hits['?'], 'coverage': fraction(covered, total), 'slot_agreement': fraction(hits[goal], covered)}
    return dict(held_records=held.records, tokens=dict(labels), types=dict(types), token_coverage=fraction(labels['N'] + labels['V'], sum(labels.values())), type_coverage=fraction(types['N'] + types['V'], sum(types.values())), families=tests)


def audit(folder, words, predictions, output, train_segments):
    # Sample independently of grammatical cue positions from held-out token
    # positions. Stable hash ranking and one occurrence per selected spelling.
    chosen = defaultdict(dict)
    for rec, lan, side, segments in records(folder, words):
        if side != 'test':
            continue
        for p, segment in enumerate(segments):
            if tuple(segment) in train_segments[lan]:
                continue
            for i, word in enumerate(segment):
                label = predictions[lan].get(word, ('?',))[0]
                if label == '?':
                    continue
                score = sha256(f'{rec}/{p}/{i}'.encode()).hexdigest()
                group = chosen[lan, label]
                if word not in group or score < group[word][0]:
                    group[word] = (score, rec, p+1, i+1, ' '.join(segment[max(i-5, 0):i] + ['['+word+']'] + segment[i+1:i+6]))
    with output.open('w', encoding='utf-8') as handle:
        writer = csv.writer(handle, delimiter='\t', lineterminator='\n')
        writer.writerow(('language', 'prediction', 'word', 'record', 'paragraph', 'position', 'context'))
        for (lan, label), group in sorted(chosen.items()):
            for word, (_, rec, p, i, context) in sorted(group.items(), key=lambda kv: kv[1][0])[:20]:
                writer.writerow((lan, label, word, rec, p, i, context))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('prepared', type=Path); cli.add_argument('output', type=Path)
    args = cli.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    words = read_forms(args.prepared)
    predictions = {}; result = {}
    train_segments = defaultdict(set)
    for rec, lan, side, segments in records(args.prepared, words):
        if side == 'train':
            train_segments[lan].update(map(tuple, segments))
    for lan in RULES:
        train = collect(args.prepared, words, lan, 'train')
        test = collect(args.prepared, words, lan, 'test')
        clean = collect(args.prepared, words, lan, 'test', exclude=train_segments[lan])
        predictions[lan] = predict(lan, train)
        res = evaluate(lan, predictions[lan], test)
        res['training'] = dict(records=train.records, tokens=train.total, types=len(train.tokens), family_totals=dict(train.family_totals))
        res['deduplicated_heldout'] = evaluate(lan, predictions[lan], clean)
        res['duplicate_test_paragraphs_removed'] = clean.duplicates
        res['duplicate_test_tokens_removed'] = clean.duplicate_tokens
        res['cross_family_heldout'] = {}
        res['cross_family_deduplicated_heldout'] = {}
        for family in RULES[lan]:
            ablated = collect(args.prepared, words, lan, 'train', family)
            preds = {word: profile(lan, word, ablated, omit=family) for word in ablated.tokens}
            res['cross_family_heldout'][family] = evaluate(lan, preds, test)['families'][family]
            res['cross_family_deduplicated_heldout'][family] = evaluate(lan, preds, clean)['families'][family]
        result[lan] = res
        with (args.output / f'{lan}-affinities.tsv').open('w', encoding='utf-8') as handle:
            writer = csv.writer(handle, delimiter='\t', lineterminator='\n')
            writer.writerow(('word', 'affinity', 'train_occurrences', 'N_hits', 'V_hits', 'N_docs', 'V_docs', 'N_lift', 'V_lift', 'N_families', 'V_families', 'abstention_reason'))
            for word, (label, stats, reason) in sorted(predictions[lan].items()):
                a, b = stats['N'], stats['V']
                writer.writerow((word, label, train.tokens[word], a['support'], b['support'], a['docs'], b['docs'], round(a['lift'], 3), round(b['lift'], 3), ','.join(a['families']), ','.join(b['families']), reason))
    (args.output / 'results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    audit(args.prepared, words, predictions, args.output / 'audit.tsv', train_segments)


if __name__ == '__main__':
    main()
