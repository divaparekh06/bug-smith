import ast
from .runner import run

def same_code(a: str, b: str) -> bool:
    return ast.dump(ast.parse(a)) == ast.dump(ast.parse(b))

def check(item: dict, buggy: str) -> str:
    """'valid', or the reason the candidate was rejected."""
    try:
        if same_code(item["code"], buggy):
            return "unchanged"
    except (SyntaxError, ValueError):
        return "syntax_error"
    if run(buggy, item["visible"]) != "pass":
        return "fails_visible"
    status = run(buggy, item["hidden"])
    return {"fail": "valid", "pass": "passes_hidden"}.get(status, "crash_or_timeout")
