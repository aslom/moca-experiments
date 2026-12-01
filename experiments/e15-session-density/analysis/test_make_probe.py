import json

from make_probe import main

STANDIN = {"opaque", "build", "host_infra"}


def write(path, rows):
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def test_the_points_own_classes_are_the_ones_probed(tmp_path):
    # E17D-D2: pycache-l2's library has five classes and its corpus three; --classes names the three,
    # or the rung would plan calls the corpus has none of.
    corpus = tmp_path / "corpus.jsonl"
    write(corpus, [{"calls": [{"class": c, "dur_ms": 300, "work_ms": 300, "gap_ms": 2000} for c in ("py_requery", "py_refit", "py_short")]}])
    lib = tmp_path / "library.json"
    lib.write_text(json.dumps({"classes": {c: [{"cmd": "true", "nominal_ms": 300}]
                                           for c in ("py_requery", "py_refit", "py_short", "py_analyze", "py_test")}}))
    out = tmp_path / "out"
    out.mkdir()
    main([str(corpus), str(lib), str(out), "--classes", "py_requery py_refit py_short"])
    got = set((out / "classes.txt").read_text().split())
    assert got == {"py_requery", "py_refit", "py_short"} | STANDIN
    assert not (out / "py_analyze").exists()


def test_a_class_from_the_corpus_keeps_its_measured_invocations(tmp_path):
    corpus = tmp_path / "corpus.jsonl"
    write(corpus, [{"calls": [{"class": "py_requery", "dur_ms": 4500, "work_ms": 4500, "gap_ms": 2000}]}])
    lib = tmp_path / "library.json"
    lib.write_text(json.dumps({"classes": {"py_requery": [{"cmd": "true", "nominal_ms": 300}]}}))
    out = tmp_path / "out"
    out.mkdir()
    main([str(corpus), str(lib), str(out), "--per-class", "3"])
    rep = json.loads((out / "py_requery" / "corpus-report.json").read_text())
    assert rep["from_corpus"] is True
    calls = [json.loads(l) for l in (out / "py_requery" / "corpus.jsonl").read_text().splitlines()]
    assert len(calls[0]["calls"]) == 3


def test_without_classes_every_library_class_is_probed(tmp_path):
    # The pre-E17 points' behaviour, pinned by the E15 golden: the library decides.
    corpus = tmp_path / "corpus.jsonl"
    write(corpus, [{"calls": [{"class": "read", "dur_ms": 300, "work_ms": 300, "gap_ms": 2000}]}])
    lib = tmp_path / "library.json"
    lib.write_text(json.dumps({"classes": {c: [{"cmd": "true", "nominal_ms": 300}] for c in ("read", "test")}}))
    out = tmp_path / "out"
    out.mkdir()
    main([str(corpus), str(lib), str(out)])
    assert set((out / "classes.txt").read_text().split()) == {"read", "test"} | STANDIN
