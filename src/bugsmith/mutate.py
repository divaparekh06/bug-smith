"""Rule-based mutations: the baseline that the fine-tuned model has to beat."""
import ast
import copy

BUG_TYPES = ["off_by_one", "wrong_comparison", "wrong_boolean",
             "mutable_default", "missed_edge_case"]

SWAP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt,
        ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}

def _edits(node, bug_type):
    """Yield in-place edit functions that apply to this node."""
    if bug_type == "off_by_one" and isinstance(node, ast.Constant) and type(node.value) is int:
        for d in (1, -1):
            yield lambda n, d=d: setattr(n, "value", n.value + d)
    if bug_type == "wrong_comparison" and isinstance(node, ast.Compare) and type(node.ops[0]) in SWAP:
        yield lambda n: n.ops.__setitem__(0, SWAP[type(n.ops[0])]())
    if bug_type == "wrong_boolean" and isinstance(node, ast.BoolOp):
        yield lambda n: setattr(n, "op", ast.Or() if isinstance(n.op, ast.And) else ast.And())
    if bug_type == "missed_edge_case" and isinstance(getattr(node, "body", None), list):
        for i, child in enumerate(node.body):
            if isinstance(child, ast.If) and not child.orelse and len(node.body) > 1:
                yield lambda n, i=i: n.body.pop(i)
    # mutable_default needs a restructured function, so no rule covers it.

def mutants(code: str, bug_type: str):
    tree = ast.parse(code)
    for index, node in enumerate(ast.walk(tree)):
        for k in range(len(list(_edits(node, bug_type)))):
            new = copy.deepcopy(tree)
            target = list(ast.walk(new))[index]
            list(_edits(target, bug_type))[k](target)
            yield ast.unparse(new)
