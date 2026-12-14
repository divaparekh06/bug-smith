"""Load functions as {id, code, visible, hidden}."""
import ast
import random
from .runner import run

SAMPLE = [
    ("total_positive", "def total_positive(xs):\n    total = 0\n    for x in xs:\n        if x > 0:\n            total += x\n    return total",
     ["total_positive([1, 2]) == 3"], ["total_positive([-5, 2]) == 2", "total_positive([1, 1, 1]) == 3"]),
    ("is_adult_member", "def is_adult_member(age, member):\n    return age >= 18 and member",
     ["is_adult_member(30, True) == True"], ["is_adult_member(18, True) == True", "is_adult_member(10, True) == False"]),
    ("first_or_none", "def first_or_none(xs):\n    if not xs:\n        return None\n    return xs[0]",
     ["first_or_none([4, 5]) == 4"], ["first_or_none([]) is None"]),
]

def _asserts(exprs):
    return "\n".join(f"assert {e}" for e in exprs)

def sample_items():
    return [{"id": n, "code": c, "visible": _asserts(v), "hidden": _asserts(h)} for n, c, v, h in SAMPLE]

def _nudge(v, rng):
    if type(v) is int:
        return rng.choice([0, 1, -1, v + 1, v - 1, -v])
    if isinstance(v, list):
        return rng.choice([[], v[:1], v[:-1], v[::-1], v + v[:1], [_nudge(x, rng) for x in v]])
    if isinstance(v, str):
        return rng.choice(["", v[:1], v[:-1], v[::-1], v.upper()])
    return v

def extra_asserts(code, tests, imports, seed, tries=12):
    """More hidden tests: perturb inputs and use the correct function as the oracle."""
    rng, out = random.Random(seed), []
    for test in tests:
        try:
            call = ast.parse(test).body[0].test.left
            name, args = call.func.id, [ast.literal_eval(a) for a in call.args]
        except Exception:
            continue
        for _ in range(tries):
            src = f"{name}({', '.join(repr(_nudge(a, rng)) for a in args)})"
            # Keep only inputs where the reference gives the same plain value twice.
            probe = (f"{imports}\nimport ast\nr = {src}\nassert r == {src}\n"
                     "assert ast.literal_eval(repr(r)) == r")
            oracle = f"{imports}\n{code}\nprint(repr({src}))"
            if run(code, probe) != "pass":
                continue
            import subprocess, sys
            try:
                p = subprocess.run([sys.executable, "-I", "-c", oracle], capture_output=True,
                                   text=True, timeout=6)
                value = p.stdout.strip().splitlines()[-1]
                ast.literal_eval(value)
            except Exception:
                continue
            out.append(f"assert {src} == {value}")
    return list(dict.fromkeys(out))

def mbpp_items(seed=42):
    from datasets import load_dataset
    ds = load_dataset("google-research-datasets/mbpp", "sanitized")
    held_out = {r["entry_point"] for r in load_dataset("evalplus/humanevalplus", split="test")}
    for split in ds:
        for r in ds[split]:
            tests = r["test_list"]
            imports = "\n".join(r.get("test_imports") or [])
            if len(tests) < 2 or any(f"def {n}(" in r["code"] for n in held_out):
                continue
            hidden = tests[1:] + extra_asserts(r["code"], tests, imports, seed + r["task_id"])
            item = {"id": f"mbpp-{r['task_id']}", "code": r["code"],
                    "visible": f"{imports}\n{tests[0]}", "hidden": "\n".join([imports, *hidden])}
            if run(item["code"], item["visible"]) == run(item["code"], item["hidden"]) == "pass":
                yield item

def humaneval_items():
    """Final test set: original HumanEval tests are visible, HumanEval+ tests are hidden."""
    from datasets import load_dataset
    basic = {r["task_id"]: r for r in load_dataset("openai/openai_humaneval", split="test")}
    for r in load_dataset("evalplus/humanevalplus", split="test"):
        b, code = basic[r["task_id"]], r["prompt"] + r["canonical_solution"]
        item = {"id": r["task_id"], "code": code,
                "visible": f"{b['test']}\ncheck({b['entry_point']})",
                "hidden": f"{r['test']}\ncheck({r['entry_point']})"}
        if run(code, item["visible"]) == run(code, item["hidden"]) == "pass":
            yield item
