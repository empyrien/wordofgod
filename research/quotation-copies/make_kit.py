"""Write the list of places for the readers and, separately, the key that says where each wording comes from.

Usage: python3 make_kit.py <out: places for readers.md> <out: key.json>

Sources: I = INBA 3 as typed, S = second text, Q = quotation. The order of the wordings is random (seed 20261212).
"""
import json
import random
import sys

# id, chapter, class, words before, {wording: sources}, words after, images to try (Princeton 41, Bayanic scan)
PLACES = [
    ('p01', 4, 'd', 'قد قدر الله لأحدهما حول الباب جنتين من الشجرين', {'مرتفعين': 'I', 'المرتفعين': 'Q', 'مرتفعا': 'S'}, 'أحدهما يسقى الماء في الحوضين'),
    ('p02', 4, 'b', 'في أرض المغربين وقد كان له', {'حيتان': 'IQ', 'حيطان': 'S'}, 'في إحدى الخليجين فقال'),
    ('p03', 4, 'a', 'في إحدى الخليجين فقال', {'لصاحبيه': 'I', 'لصاحبه': 'SQ'}, 'الأولين'),
    ('p04', 4, 'b', 'الأولين', {'إنكما': 'IQ', 'أيكما': 'S'}, 'على الأمر في الآخرين'),
    ('p05', 28, 'a', 'وإن لك الكرة بعد هذه الدورة', {'بالحق هنالك': 'I', 'بالحق الأكبر هنالك': 'SQ'}, 'فأظهر من السر سرا على قدر'),
    ('p06', 28, 'a', 'فأظهر من السر سرا على قدر', {'سم من الإبرة': 'I', 'سم الإبرة': 'SQ'}, 'في الطور الأكبر ليموتن الطوريون'),
    ('p07', 28, 'divided', 'وهو الله قد كان عليك', {'على الحق بالحق': 'I', 'بالحق على الحق': 'SQ'}, 'حفيظا يا قرة العين'),
    ('p08', 29, 'c', 'ومن في الفردوس بالحق الأكبر', {'لمشتاقة على نفس': 'IS', 'لمشتاقة لنفس': 'Q'}, 'قد قتلت في سبيله'),
    ('p09', 30, 'I corrected', 'يوسف أيها الباب الأكبر أعرض عن', {'هذا الشجرة': 'I', 'هذه الشجرة': 'SQ'}, 'المخرجة في الباب على الأرض بغير الحق'),
    ('p10', 54, 'a', 'هذا العين الصفراء قد قتلناه في هيكل المرئي', {'لما قدر الله': 'I', 'لما قد قدر الله': 'SQ'}, 'في الكتاب حظا من'),
    ('p11', 54, 'a', 'في الكتاب حظا من', {'أبواه': 'I', 'أبويه': 'SQ'}, 'فخشينا أن يرهقهما خلال النار'),
    ('p12', 57, 'a', 'ما ننطق عن الهوى وما ننزل', {'حرفا في': 'I', 'حرفا من': 'SQ'}, 'ذلك الكتاب إلا بإذن الله'),
    ('p13', 57, 'c', 'سر هذا الباب مستور تحت عماء السطر و', {'مرقوم فوق': 'IS', 'مرقوم ما فوق': 'Q'}, 'حجاب الستر بأيدي الله'),
    ('p14', 57, 'a', 'حجاب الستر بأيدي الله', {'رب السر والسطر': 'I', 'رب الستر والسطر': 'SQ'}, 'ولقد خلق الله في حول ذلك الباب'),
    ('p15', 57, 'a', 'هنالك يحمل عرش الله ملائكة العماء', {'الأنفس في': 'I', 'في الأنفس': 'SQ'}, 'الثمان وقد كان الحكم في أم الكتاب'),
    ('p16', 57, 'c', 'وقد كان الحكم في أم الكتاب مشهودا', {'فيومئذ': 'IS', 'فسوف': 'Q'}, 'يعرضون المجرمون على الرحمن'),
    ('p17', 57, 'c', 'على الرحمن في حول العرش على الحق بالحق', {'زمرا': 'IS', 'رمزا': 'Q'}, 'فما من نفس نحكم عليه باليمين'),
    ('p18', 58, 'b', 'قديرا يا سيد الأكبر ما أنا', {'بشيء': 'IQ', 'شيء': 'S'}, 'إلا وقد أقامتني قدرتك على الأمر'),
    ('p19', 58, 'a', 'نصيرا يا بقية الله قد', {'أفديت': 'I', 'فديت': 'SQ'}, 'بكلي لك'),
]
IMAGES = {4: ('11, also 10, 12', '6 to 10'), 28: ('45 to 48', '44 to 47'), 29: ('47 to 50', '46 to 49'), 30: ('50 to 53', '49 to 52'),
          54: ('91 to 94', '94 to 97'), 57: ('97 to 100', '100 to 103'), 58: ('100 to 102', '103 to 106')}


def main():
    rng = random.Random(20261212)
    key, lines = {}, []
    for pid, chapter, kind, before, wordings, after in PLACES:
        order = list(wordings)
        rng.shuffle(order)
        key[pid] = dict(chapter=chapter, place_class=kind, **{label: dict(wording=w, found_in=wordings[w]) for label, w in zip('ABC', order)})
        pr, ba = IMAGES[chapter]
        lines.append(f'- **{pid}**: chapter {chapter}. Princeton images {pr}. Bayanic images {ba}.\n  Before: «{before}»\n'
                     + ''.join(f'  {label}: «{w}»\n' for label, w in zip('ABC', order)) + f'  After: «{after}»')
    with open(sys.argv[1], 'w', encoding='utf-8') as f:
        f.write('# The places\n\n' + '\n'.join(lines) + '\n')
    with open(sys.argv[2], 'w', encoding='utf-8') as f:
        json.dump(key, f, ensure_ascii=False, indent=1)
        f.write('\n')


if __name__ == '__main__':
    main()
