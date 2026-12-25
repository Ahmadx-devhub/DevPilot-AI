"""AST parsing is static: it never executes user Python."""

import ast


def check_syntax(code):
    try:
        ast.parse(code)
        return {"valid": True, "message": "Python syntax is valid.", "line": None}
    except (SyntaxError, ValueError, RecursionError) as exc:
        return {"valid": False, "message": getattr(exc, "msg", "Invalid or deeply nested Python syntax."), "line": getattr(exc, "lineno", None)}
