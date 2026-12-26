"""Train abstaining word/cue labels on UD, then evaluate fixed rules on UD test.

Usage: python3 classify.py ../sources/ud > results.json
The model remains in memory; output contains counts and rates only.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import unicodedata

FOLD = str.maketrans('آأإٱیکىۀ', 'اااايكيه')
CLOSED = frozenset(('ADP', 'AUX', 'CCONJ', 'DET', 'PART', 'PRON', 'SCONJ'))
CLASSES = ('NOUN', 'VERB', 'ADJ', 'GRAMMAR_ONLY', 'OTHER')
CUES = ('NOUN_NON_LVC', 'FINITE_VERB', 'HAS_ADP', 'HAS_AUX',
        'HAS_CCONJ', 'HAS_DET', 'HAS_PART', 'HAS_PRON', 'HAS_SCONJ',
        'CASE_REL', 'CC_REL', 'MARK_REL', 'DET_REL', 'NEG_FEAT')
MIN_COUNT = 10
MIN_SHARE = 0.97
MIN_WILSON = 0.80


@lru_cache(maxsize=100_000)
def normalize(text):
    """Use the same Arabic/Persian word normalization as prepare.py's inv.normalize."""
    chars = []
    for char in unicodedata.normalize('NFKC', text).translate(FOLD):
        if unicodedata.category(char).startswith('M') or char in 'ـ\u200c\u200d':
            continue
        chars.append(char if char.isalpha() and 'ARABIC' in unicodedata.name(char, '') else ' ')
    return ' '.join(''.join(chars).split())


def sentences(path):
    raw = None
    rows = []
    with path.open(encoding='utf-8') as source:
        for line in source:
            line = line.rstrip('\n')
            if line.startswith('# text = '):
                raw = line[len('# text = '):]
            elif line and not line.startswith('#'):
                rows.append(line.split('\t'))
            elif not line and rows:
                yield raw, rows
                raw, rows = None, []
    if rows:
        yield raw, rows


def surface(rows):
    """One spelling plus its UD constituents, using range rows for joined clitics."""
    components = {int(row[0]): row for row in rows if row[0].isdigit()}
    consumed = 0
    for row in rows:
        identifier = row[0]
        if '.' in identifier:
            continue
        if '-' in identifier:
            start, consumed = map(int, identifier.split('-'))
            yield row[1], [components[i] for i in range(start, consumed + 1)]
        elif int(identifier) > consumed:
            yield row[1], [row]


def label(parts):
    tags = frozenset(row[3] for row in parts)
    content = tags - CLOSED
    if not content:
        primary = 'GRAMMAR_ONLY'
    elif content in (frozenset(('NOUN',)), frozenset(('VERB',)), frozenset(('ADJ',))):
        primary = next(iter(content))
    else:
        primary = 'OTHER'
    cue = {f'HAS_{pos}' for pos in tags & CLOSED}
    relations = {row[7].split(':')[0] for row in parts}
    for rel in ('case', 'cc', 'mark', 'det'):
        if rel in relations:
            cue.add(rel.upper() + '_REL')
    if primary == 'NOUN' and not any(row[7].startswith('compound:lvc') for row in parts):
        cue.add('NOUN_NON_LVC')
    for row in parts:
        features = dict(field.split('=', 1) for field in row[5].split('|') if '=' in field)
        if features.get('Polarity') == 'Neg':
            cue.add('NEG_FEAT')
        if primary == 'VERB' and row[3] == 'VERB':
            form = features.get('VerbForm')
            person = features.get('Person')
            finite = form == 'Fin' or (form is None and person is not None and (
                features.get('Aspect') == 'Perf' or features.get('Tense') is not None))
            if finite:
                cue.add('FINITE_VERB')
    return primary, frozenset(cue)


def examples(path, meta):
    for raw, rows in sentences(path):
        words = []
        entries = []
        for spelling, parts in surface(rows):
            word = normalize(spelling)
            if not word:
                continue
            assert ' ' not in word, 'Normalized surface spans multiple words'
            words.append(word)
            primary, cues = label(parts)
            entries.append((word, spelling, primary, cues))
            meta['orthographic_words'] += 1
            meta['multi_component_words'] += len(parts) > 1
            meta['multi_open_tag_words'] += len({row[3] for row in parts} - CLOSED) > 1
            for row in parts:
                meta['component_UPOS_' + row[3]] += 1
                meta['component_NOUN_compound_lvc'] += row[3] == 'NOUN' and row[7].startswith('compound:lvc')
                meta['component_NOUN_flat'] += row[3] == 'NOUN' and row[7].split(':')[0] == 'flat'
        assert raw is not None and words == normalize(raw).split(), 'Surface alignment failed'
        meta['sentences_aligned'] += 1
        yield from entries


def wilson_lower(success, n, z=1.959963984540054):
    if not n:
        return None
    p = success / n
    denom = 1 + z * z / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom


def accepted(success, n):
    return n >= MIN_COUNT and success / n >= MIN_SHARE and wilson_lower(success, n) >= MIN_WILSON


class Model:
    def __init__(self, path):
        self.meta = Counter()
        self.count = Counter()
        self.pos = defaultdict(Counter)
        self.cues = defaultdict(Counter)
        raw_forms = defaultdict(set)
        for word, spelling, primary, cue in examples(path, self.meta):
            self.count[word] += 1
            self.pos[word][primary] += 1
            self.cues[word].update(cue)
            raw_forms[word].add(spelling)
        self.meta['distinct_normalized_words'] = len(self.count)
        self.meta['distinct_normalized_words_with_multiple_spellings'] = sum(len(v) > 1 for v in raw_forms.values())
        self.meta['distinct_normalized_words_with_multiple_classes'] = sum(len(v) > 1 for v in self.pos.values())
        self.meta['occurrences_of_class_ambiguous_normalized_words'] = sum(self.count[w] for w in self.count if len(self.pos[w]) > 1)

    def classify(self, spelling, strict=True):
        """An abstention is None; missing cues mean unclassified, never absent."""
        word = normalize(spelling)
        classes = self.pos.get(word)
        if not classes:
            return None, frozenset()
        n = self.count[word]
        top = classes.most_common()
        if len(top) > 1 and top[0][1] == top[1][1]:
            primary = None
        else:
            primary = top[0][0] if not strict or accepted(top[0][1], n) else None
        cues = frozenset(cue for cue, count in self.cues[word].items() if accepted(count, n))
        return primary, cues


def agreement(one, other, spelling):
    primary1, cues1 = one.classify(spelling)
    primary2, cues2 = other.classify(spelling)
    return primary1 if primary1 == primary2 else None, cues1 & cues2


def proportion(a, b):
    return round(a / b, 6) if b else None


class Metrics:
    def __init__(self):
        self.actual = Counter()
        self.predicted = Counter()
        self.correct = Counter()
        self.predicted_forms = defaultdict(Counter)
        self.correct_forms = defaultdict(Counter)
        self.gold_forms = defaultdict(set)
        self.confusion = defaultdict(Counter)
        self.words = set()
        self.count = 0
        self.total_primary = 0
        self.total_any = 0

    def record(self, word, primary, cues, predicted, predicted_cues):
        self.count += 1
        self.words.add(word)
        self.total_primary += predicted is not None
        self.total_any += predicted is not None or bool(predicted_cues)
        gold_ids = set(cues) | {primary}
        predicted_ids = set(predicted_cues) | ({predicted} if predicted is not None else set())
        self.actual.update(gold_ids)
        self.predicted.update(predicted_ids)
        self.correct.update(gold_ids & predicted_ids)
        for item in gold_ids:
            self.gold_forms[item].add(word)
        for item in predicted_ids:
            self.predicted_forms[item][word] += 1
            if item in gold_ids:
                self.correct_forms[item][word] += 1
        self.confusion[predicted or 'ABSTAIN'][primary] += 1

    def result(self):
        rows = {}
        for item in (*CLASSES, *CUES):
            pred = self.predicted[item]
            gold = self.actual[item]
            match = self.correct[item]
            form_counts = self.predicted_forms[item]
            form_rates = [self.correct_forms[item][word] / count for word, count in form_counts.items()]
            rows[item] = {'gold_tokens': gold, 'predicted_tokens': pred, 'correct_tokens': match,
                          'precision': proportion(match, pred), 'precision_wilson_lower': (round(wilson_lower(match, pred), 6) if pred else None),
                          'recall': proportion(match, gold), 'predicted_fraction_all_tokens': proportion(pred, self.count),
                          'gold_forms': len(self.gold_forms[item]), 'predicted_forms': len(form_counts),
                          'precision_form_macro': proportion(sum(form_rates), len(form_rates))}
        return {'tokens': self.count, 'forms': len(self.words), 'primary_coverage': proportion(self.total_primary, self.count),
                'primary_accuracy_selected': proportion(sum(self.correct[c] for c in CLASSES), self.total_primary),
                'any_label_coverage': proportion(self.total_any, self.count), 'rows': rows,
                'primary_confusion_predicted_to_gold': {k: dict(v) for k,v in self.confusion.items()}}


def evaluate(path, model, other):
    meta = Counter()
    baseline = Metrics()
    strict = Metrics()
    bilingual = Metrics()
    for word, _, primary, cues in examples(path, meta):
        meta['seen_training_word'] += word in model.count
        meta['seen_both_training_words'] += word in model.count and word in other.count
        baseline.record(word, primary, cues, *model.classify(word, strict=False))
        strict.record(word, primary, cues, *model.classify(word))
        bilingual.record(word, primary, cues, *agreement(model, other, word))
    return {'metadata': dict(meta), 'majority_primary_baseline_shared_strict_cues': baseline.result(), 'strict': strict.result(), 'bilingual_agreement': bilingual.result()}


def file_hash(path):
    h = sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def main(root):
    models = {language: Model(root / f'{language}-train.conllu') for language in ('ar','fa')}
    results = {'rule': {'minimum_count': MIN_COUNT, 'minimum_empirical_share': MIN_SHARE, 'minimum_wilson_95_lower': MIN_WILSON},
               'train': {language: dict(model.meta) for language, model in models.items()},
               'test': {language: evaluate(root / f'{language}-test.conllu', models[language], models[other])
                        for language, other in (('ar','fa'), ('fa','ar'))},
               'source_sha256': {name: file_hash(root / name) for name in ('ar-train.conllu','ar-test.conllu','fa-train.conllu','fa-test.conllu')}}
    print(json.dumps(results, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
