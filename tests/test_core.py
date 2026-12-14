from bugsmith.data import sample_items
from bugsmith.mutate import mutants
from bugsmith.runner import run
from bugsmith.validate import check

def test_runner_statuses():
    assert run("x = 1", "assert x == 1") == "pass"
    assert run("x = 1", "assert x == 2") == "fail"
    assert run("x = 1", "y") == "error"
    assert run("while True: pass", "", timeout=1) == "timeout"

def test_references_pass_their_tests():
    for item in sample_items():
        assert run(item["code"], item["visible"]) == "pass"
        assert run(item["code"], item["hidden"]) == "pass"
        assert check(item, item["code"]) == "unchanged"

def test_rules_make_a_valid_bug():
    item = sample_items()[1]
    assert "valid" in [check(item, m) for m in mutants(item["code"], "wrong_comparison")]
