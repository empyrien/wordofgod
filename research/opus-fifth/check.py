"""Checks of the fifth study on invented text. Nothing here opens the collection.

    python3 -B research/opus-fifth/check.py                 all checks
    python3 -B research/opus-fifth/check.py NAME [NAME...]   some of them
    python3 -B research/opus-fifth/check.py --large          three libraries that go through every gate of the plan
    python3 -B research/opus-fifth/check.py --timing         every stage on invented text of the full size
    python3 -B research/opus-fifth/check.py --show           samples of the prompts and results

check_counts.py has the checks of words, numbers, quotations and tests 1 and 2, check_sets.py those of test 3 and the
planted checks, check_run.py those of the seals, the replies, the readers and the whole run, and check_reviews.py the
examples of the sixteen reviewers.

The last line of a full run is a digest of every file written on the way. Two runs must print the same one:
Python changes its hash seed from run to run, and the checks themselves change the order of the records.
"""
import argparse
import sys
import time
import traceback

import check_base
import check_counts, check_reviews, check_run, check_sets  # noqa: E401,F401  (each adds its checks to the list)
import fifth_stats as S


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    known = {f.__name__: f for f in check_base.TESTS}
    if len(known) != len(check_base.TESTS):
        raise SystemExit("Two checks have the same name.")
    parser.add_argument("names", nargs="*", help="checks to run: " + ", ".join(known))
    for name, words in (("large", "three libraries that go through every gate, with the effect, without it, and too strong"),
                        ("timing", "all stages on invented text of the full size, with time and memory"),
                        ("show", "run all stages on invented text and print samples of the files")):
        parser.add_argument("--" + name, action="store_true", help=words)
    args = parser.parse_args(argv)
    for name in ("large", "timing", "show"):
        if getattr(args, name):
            getattr(check_run, name)()
            return 0
    wrong = [n for n in args.names if n not in known]
    if wrong:
        parser.error("no such check: " + " ".join(wrong))
    failed, begin = [], time.time()
    for f in [known[n] for n in args.names] or check_base.TESTS:
        start = time.time()
        try:
            f()
        except Exception:
            failed.append(f.__name__)
            print("FAILED {}".format(f.__name__))
            traceback.print_exc(limit=-3, file=sys.stdout)
        else:
            print("ok     {} ({:.1f} s)".format(f.__name__, time.time() - start), flush=True)
    files = check_base.DIGESTS
    if files:
        print("digest of {} files: {}".format(len(files), S.digest(*("{} {}".format(*x) for x in sorted(files.items())))))
    print("{} checks, {} failed{}, {:.0f} s, Python {}".format(
        len(args.names) or len(check_base.TESTS), len(failed), ": " + " ".join(failed) if failed else "", time.time() - begin,
        sys.version.split()[0]))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
