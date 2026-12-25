"""Tiny educational static checks. This is not a complete Python linter."""

import ast
from tools.syntax_checker import check_syntax


def analyze_code(code):
    syntax = check_syntax(code)
    if not syntax["valid"]:
        return [{"title": "Syntax error", "explanation": syntax["message"], "line": syntax["line"], "severity": "error"}]
    tree = ast.parse(code)
    issues = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for default in [*node.args.defaults, *node.args.kw_defaults]:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    issues.append({"title": "Mutable default argument", "explanation": "Default containers are reused between calls.", "line": node.lineno, "severity": "warning"})
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Div, ast.FloorDiv)):
            if isinstance(node.right, ast.Constant) and node.right.value == 0:
                issues.append({"title": "Division by zero", "explanation": "The divisor is a literal zero.", "line": node.lineno, "severity": "error"})
            elif isinstance(node.right, ast.Call) and isinstance(node.right.func, ast.Name) and node.right.func.id == "len":
                issues.append({"title": "Possible empty-input division", "explanation": "A zero-length input could produce a zero divisor; verify input checks.", "line": node.lineno, "severity": "warning"})
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            issues.append({"title": "Bare except", "explanation": "A bare except may hide unexpected failures.", "line": node.lineno, "severity": "warning"})
    return issues[:8]
