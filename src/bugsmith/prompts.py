import re

SYSTEM = ("You plant exactly one subtle bug of the requested type in a Python function. "
          "Keep the name and signature. Reply with only the full modified code in one python block.")

SHOT_CODE = "def has_room(used, size):\n    return used < size"
SHOT_BUG = "def has_room(used, size):\n    return used <= size"

def user(code, bug_type):
    return f"Bug type: {bug_type}\n```python\n{code}\n```"

def answer(code):
    return f"```python\n{code}\n```"

def messages(code, bug_type, few_shot=False):
    shot = [{"role": "user", "content": user(SHOT_CODE, "wrong_comparison")},
            {"role": "assistant", "content": answer(SHOT_BUG)}] if few_shot else []
    return [{"role": "system", "content": SYSTEM}, *shot,
            {"role": "user", "content": user(code, bug_type)}]

def extract(text):
    blocks = re.findall(r"```(?:python)?\n(.*?)```", text, re.S)
    return (blocks[-1] if blocks else text).strip()
