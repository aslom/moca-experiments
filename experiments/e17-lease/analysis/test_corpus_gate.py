"""The pycache-l2 corpus's duration gate (PR #41 review): a placeholder corpus is refused unless the
seal accepted it; a measured one always passes."""
import json

import corpus_gate as G


def test_placeholder_refused_without_the_seal():
    ok, why = G.gate({"durations_ms": {"py_requery": 6500, "py_refit": 17400}, "l2_durations_from": None}, {})
    assert not ok
    assert "placeholder" in why and "--l2-durations-from" in why


def test_placeholder_accepted_when_the_seal_says_so():
    ok, why = G.gate({"l2_durations_from": None},
                     {"corpus": {"placeholder_l2_durations_accepted": True, "accepted_by": "seal 2026-11-30"}})
    assert ok and "accepted at the seal" in why


def test_measured_durations_pass_without_a_seal_record():
    ok, _ = G.gate({"l2_durations_from": {"file": "l2cal.json", "sha256": "x"}}, {})
    assert ok


def test_an_empty_acceptance_does_not_count():
    # only a real true: a missing or falsy key is not an acceptance.
    for v in ({}, {"placeholder_l2_durations_accepted": False}, None):
        ok, _ = G.gate({"l2_durations_from": None}, {"corpus": v})
        assert not ok


def test_main_reads_files_and_returns_its_exit_code(tmp_path):
    rep = tmp_path / "report.json"
    rep.write_text(json.dumps({"l2_durations_from": None}))
    pred = tmp_path / "pred.json"
    pred.write_text(json.dumps({"sealed": True}))
    assert G.main([str(rep), str(pred)]) == 1
    pred.write_text(json.dumps({"corpus": {"placeholder_l2_durations_accepted": True}}))
    assert G.main([str(rep), str(pred)]) == 0
    assert G.main([str(tmp_path / "nope.json"), str(pred)]) == 2
