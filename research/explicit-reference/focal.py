"""Run the locked diagnostic once, resolving the two target PINs as PINs, not family IDs.

No scores from the initial invocation. BH00018 belongs to a larger transitive copy
family. Carry over that entire family's split, and use only the intended record.
"""
import sys
import reference as diagnostic


def focal_records(records, select=diagnostic.main_records):
    reps = select(records)
    before = len(reps)
    for pin in (diagnostic.A, diagnostic.B):
        target = records[pin]
        assert target.panel == "BH" and target.ids
        reps.pop(target.family)
        assert pin not in reps
        reps[pin] = diagnostic.Rec(pin, pin, target.panel, target.lang, target.split,
                                    target.ends, target.ids)
    assert len(reps) == before
    return reps


if __name__ == "__main__":
    diagnostic.main_records = focal_records
    diagnostic.run(sys.argv)
