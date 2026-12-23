# Pause before the first corpus run

No study outcomes on the Writings are available from this branch. No primary text has been opened for the fifth study. The plan is in [plan.md](plan.md). All answers in the development runs are artificial.

* 6b2eb873 contains the initial synthetic checks. The first version's replay matched the digest in a separate working directory. The review identified problems around ties, shared passages, masks, quotation sources, unit weights and power.
* 5637eb6f records the repair state at the last completed large simulation. The initial full suite and the first large run had failures. Four corrected checks passed individually, then all three invented libraries completed in a rerun of `python3 -B check.py --large`. These are test fixtures. No claim that a full corrected suite has been independently verified. Review changes to the fixtures and their expectations before proceeding.
* This commit saves five subsequent edits of the run cache in [fifth_runs.py](fifth_runs.py). They were syntax checked only. Work stopped at the requested pause. Do not treat the head as the tested revision.

On resumption, complete the review response and check the three cache keys, eviction, callers and strict versus relaxed decisions. Compare the final version against 5637eb6f. Repeat the complete synthetic suite twice with different hash seeds, the large rehearsal and timing run under the agreed resource ceiling. Independently check the formulae and the prior review issues. Record remaining failures. Preserve decisions, code and source manifest before any access to the actual passages. Do not score any fresh texts until then.
