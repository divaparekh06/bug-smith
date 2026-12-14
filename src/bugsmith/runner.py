"""Run code in a separate process with time and memory limits.

This is NOT a security sandbox. Run untrusted model output only in a throwaway
VM or container with no tokens, personal files or mounted drives.
"""
import subprocess
import sys
import tempfile

LIMITS = """
try:
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
    resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
except Exception:
    pass
"""

def run(code: str, tests: str, timeout: float = 6) -> str:
    """Return 'pass', 'fail' (assertion), 'error' or 'timeout'."""
    body = f"{code}\n\n{tests}\n"
    script = LIMITS + f"""
try:
    exec(compile({body!r}, "candidate", "exec"), {{"__name__": "candidate"}})
except AssertionError:
    raise SystemExit(3)
"""
    with tempfile.TemporaryDirectory() as tmp:
        try:
            p = subprocess.run([sys.executable, "-I", "-c", script], cwd=tmp, env={},
                               capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return "timeout"
    return {0: "pass", 3: "fail"}.get(p.returncode, "error")
