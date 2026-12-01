#!/usr/bin/env python3
"""The pycache-l2 corpus's duration gate (PR #41 review; SPEC §14.2).

    python3 corpus_gate.py CORPUS_REPORT PREDICTIONS [--json]

The corpus's dur_ms/work_ms set each call's offset_ms, and the driver sleeps until the previous send
plus offset_ms, so a corpus's durations are the level-2 SEND CADENCE, not just a planned figure. A
pycache-l2 corpus generated without --l2-durations-from carries the generator's placeholders
(py_requery 6500 ms, py_refit 17400 ms: the spike's per-Exec times) and would replay pycache's
planned work inside a level-2 arm whose calls take about 0.3 s. Nothing downstream could tell it
apart: a rung records corpus_sha256 and corpus_mean_span_min, not the durations.

So the chain refuses a placeholder corpus unless the sealed predictions accept it: the seal is where
that decision belongs (E17D-D4), and predictions-e17d.json's corpus.placeholder_l2_durations_accepted
is its record. Exit 0 when the corpus has measured durations or the seal accepts placeholders; 1 with
the reason on stdout otherwise; 2 when an input is unreadable.
"""
import json
import sys


def gate(report, predictions):
    """(ok, why). report and predictions are the loaded JSON documents."""
    measured = report.get("l2_durations_from")
    if isinstance(measured, dict) and measured.get("file"):
        return True, "l2 durations measured from %s" % measured.get("file")
    if (predictions.get("corpus") or {}).get("placeholder_l2_durations_accepted") is True:
        return True, "placeholder l2 durations accepted at the seal (%s)" % (
            (predictions.get("corpus") or {}).get("accepted_by") or "predictions-e17d.json")
    return False, ("pycache-l2 has the generator's placeholder l2 durations (corpus-report.json "
                   "l2_durations_from is null, durations_ms %s): re-generate with gen_corpora.sh "
                   "--l2-durations-from <its calibration's medians> before the measured rungs, or "
                   "record the acceptance in the sealed predictions (corpus.placeholder_l2_durations_accepted)"
                   % json.dumps(report.get("durations_ms")))


def main(argv=None):
    args = [a for a in (argv if argv is not None else sys.argv[1:]) if a != "--json"]
    if len(args) != 2:
        print("usage: corpus_gate.py CORPUS_REPORT PREDICTIONS [--json]", file=sys.stderr)
        return 2
    try:
        report = json.load(open(args[0]))
        predictions = json.load(open(args[1]))
    except (OSError, ValueError) as e:
        print("corpus_gate: %s" % e)
        return 2
    ok, why = gate(report, predictions)
    print(("corpus-gate ok: " if ok else "corpus-gate refused: ") + why)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
