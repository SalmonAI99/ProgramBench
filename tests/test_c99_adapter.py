import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "c99_run_tests", Path(__file__).resolve().parents[1] / "scripts/c99/run_tests.py"
)
assert SPEC is not None and SPEC.loader is not None
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


def test_pass_and_failure_reports():
    suite = runner.junit("Total tests: 2, passed: 2, failed: 0.\n", 0, ["a", "b"])
    assert [case.attrib for case in suite] == [
        {"classname": "c99_priv_test", "name": "a"},
        {"classname": "c99_priv_test", "name": "b"},
    ]
    assert all(len(case) == 0 for case in suite)
    suite = runner.junit(
        '{"package":"c99","filename":"c99_priv_test.mbt","test_name":"b","message":"bad <value>"}\n'
        "Total tests: 2, passed: 1, failed: 1.\n", 1, ["a", "b"],
    )
    assert len(suite[0]) == 0
    assert suite[1][0].tag == "failure"
    assert suite[1][0].text == "bad <value>"


@pytest.mark.parametrize(("output", "code"), [
    ("compiler error", 1),
    ("Total tests: 0, passed: 0, failed: 0.\n", 0),
    ("Total tests: 1, passed: 1, failed: 0.\n", 1),
    ("Total tests: 1, passed: 0, failed: 1.\n", 1),
])
def test_incomplete_runs_never_pass(output, code):
    assert runner.junit(output, code, ["a"])[0][0].tag == "error"


def test_unexpected_failure_is_rejected():
    with pytest.raises(ValueError, match="Unexpected failure"):
        runner.junit(
            '{"package":"c99","filename":"other.mbt","test_name":"a","message":"bad"}', 1, ["a"]
        )
