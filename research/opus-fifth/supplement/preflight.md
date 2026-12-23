# Independent run before access

On 23 December 2026 I compared the final program at 643898e2 with a separate directory containing its complete Python files, the two design documents and copies of the pinned project dependencies. An early attempt on an incomplete development tree stopped at the dependency check. The missing loader files were restored. This receipt is for the complete directory. The lead’s separate check and the response to the sixteen reviews are in [the audit](../audit.md). The scripts in this supplement are separate from the deciding programs.

All the following used **invented text only**, Python 3.9.6. Both seed runs passed 82 of 82 checks. The seed here controls Python hashing. It does not independently draw a new sample of authors or words. The 217 files gave the same digest each time, `8eae4f6fa3b829abf9b780f4561d1cad02f294e6efb21fc3ac15ed337052c034`.

| Check | Result |
|---|---|
| Signed randomizations, small exact tables, stratified contrasts and pair counts | 66,105, 1,225, 160 and 2,000 agreed |
| Cache size one | All 217 files matched |
| Old and new ways of representing shared material | 14,360 comparisons, no difference, including interrupted passages |
| Three simulated collections | Supported with planted effects, against without them, second test undecided under the excessive effect |
| Resource trial | All sixteen stages on 12,312 simulated records. 509 seconds, 1,281 MB peak, 1,055 MB at census. The threshold for reducing the maximum number of matches was not reached. |

From this directory, with the original commits available, run the following with a temporary location of your own for the old source.

```sh
git show bdc26b4e:research/opus-fifth/fifth_runs.py > /tmp/previous-fifth-runs.py
python3 -B compare_runs.py /tmp/previous-fifth-runs.py
PYTHONHASHSEED=1341 python3 -B ../check.py
python3 -B verify_methods.py
PYTHONHASHSEED=811 python3 -B ../check.py
PYTHONHASHSEED=811 python3 -B ../check.py --large
PYTHONHASHSEED=813 python3 -B ../check.py --timing
```

The previous file has SHA-256 `3662ad9c43bb05147395e2169900db93da7814639bbc1fe2c0710935a4b1ee77`. The earlier cache change from 5637eb6f to 33285805 also passed the then-current 79 checks on both sides. All 213 non-program files compared at that point matched. Checks on development drafts and interrupted runs are distinct from runs on real writings.

No collection or real answer was given to the implementer. The supervisor has previously studied this public inventory in other projects. What is prospective here is the design, program and order of access for **this study**. The first real run folder will be called `trial`. The five excluded families will be used first, then the resulting digest must be published before the full census. The named weaknesses in the design stand.
