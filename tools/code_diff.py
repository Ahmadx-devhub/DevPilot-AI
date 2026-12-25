"""Generate a familiar unified diff without modifying any local source file."""

import difflib


def make_diff(original, proposed):
    return "\n".join(difflib.unified_diff(original.splitlines(), proposed.splitlines(), fromfile="original.py", tofile="proposed.py", lineterm=""))
