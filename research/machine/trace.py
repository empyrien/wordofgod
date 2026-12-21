"""Small arithmetic interpreter. Each operation has to be supplied by the reader."""

import argparse
from dataclasses import dataclass, field
from pathlib import Path
import json
from states import alpha, ab, val, numbers, records, KEY, follow, words


@dataclass
class Register:
    mode: str
    total: int = 0
    seen: set = field(default_factory=set)

    def take(self, group):
        if not group or any(c not in ab for c in group):
            raise ValueError("Use a normalized, nonempty group of valued letters")
        accepted = group
        if self.mode == "groups":
            if group in self.seen:
                accepted = ""
            self.seen.add(group)
        elif self.mode == "letters":
            accepted = "".join(c for c in dict.fromkeys(group) if c not in self.seen)
            self.seen.update(accepted)
        elif self.mode != "all":
            raise ValueError(self.mode)
        increment = val(accepted) if accepted else 0
        self.total += increment
        return dict(input=group, accepted=accepted, added=increment, total=self.total)


def decimal(c):
    if c not in alpha:
        raise ValueError("Use one of the 28 letters")
    new = 10 * ab[c]
    return next((a for a in alpha if ab[a] == new), None)


def checks():
    source = numbers()["openings"]
    for arr, want in [
        (["المص", "المر"], [432, 432, 361]),
        (source[:7], [1267, 734, 361]),
        (source, [3385, 1757, 693]),
    ]:
        for mode, n in zip(("all", "groups", "letters"), want):
            reg = Register(mode)
            for item in arr:
                reg.take(item)
            assert reg.total == n
    r = Register("letters")
    assert r.take("ااا")["added"] == 1 and r.take("ا")["added"] == 0
    assert Register("letters").take("المر")["added"] == 271
    assert [decimal(c) for c in "ايقغ"] == ["ي", "ق", "غ", None]
    assert [val(x) for x in ("ذ", "ذال")] == [700, 731]
    assert [val(x) - 19 * val("اللهم") for x in ("مستغاث", "المستغاث")] == [-13, 18]
    assert val("المتكبر") - val("متكبر") == 31
    assert 19 * val("حق") - val("المستغيث") == val("هو") == 11


def run_words(cache, pin):
    w = records(cache)[pin]
    offsets = follow(w)
    trace = []
    start = 0
    for j, end in enumerate(offsets):
        row = KEY[j % 9]
        reg = Register("letters")
        changes = []
        for pos in range(start + 1, end + 1):
            part = "".join(c for c in w[pos - 1] if c in row)
            if part:
                change = reg.take(part)
                if change["added"]:
                    changes.append(dict(position=pos, **change))
        assert reg.total == val(row)
        trace.append(dict(group=row, changes=changes, position=end, word=w[end - 1]))
        start = end
    return dict(pin=pin, trace=trace, reading=words(w, offsets))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "mode", choices=["letters", "groups", "all", "shift", "tablet", "check"]
    )
    cli.add_argument("terms", nargs="*")
    args = cli.parse_args()
    checks()
    if args.mode == "check":
        result = "Arithmetic checks passed"
    elif args.mode == "tablet":
        if len(args.terms) != 2:
            cli.error("Supply original.tsv and one BH family representative")
        result = run_words(Path(args.terms[0]), args.terms[1])
    elif args.mode == "shift":
        result = [decimal(c) for c in args.terms]
    else:
        machine = Register(args.mode)
        result = [machine.take(x) for x in args.terms]
    print(json.dumps(result, ensure_ascii=False, indent=2))
