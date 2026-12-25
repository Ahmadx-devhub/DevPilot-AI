"""Three reproducible exercises for the offline demonstration."""

EXAMPLES = {
    "Division by zero": {
        "code": "def average(numbers):\n    return sum(numbers) / len(numbers)\n",
        "problem": "average([]) raises ZeroDivisionError. Return None for an empty list.",
        "fixed": "def average(numbers):\n    if not numbers:\n        return None\n    return sum(numbers) / len(numbers)\n",
        "issue": "Empty input causes division by zero",
        "explanation": "The denominator is len(numbers), which becomes zero for an empty list.",
        "line": 2,
        "changes": ["Check for an empty list before dividing.", "Return None as requested for an empty list."],
        "tests": "from solution import average\n\nassert average([]) is None\nassert average([2, 4, 6]) == 4\nassert average([-4, 4]) == 0\nprint('3 sample assertions completed')\n",
        "cases": ["Empty list returns None", "Positive numbers average correctly", "Signed numbers average correctly"],
    },
    "Off-by-one loop": {
        "code": "def total(items):\n    result = 0\n    for i in range(len(items) - 1):\n        result += items[i]\n    return result\n",
        "problem": "total([2, 3, 4]) returns 5 instead of 9. Include every item.",
        "fixed": "def total(items):\n    result = 0\n    for i in range(len(items)):\n        result += items[i]\n    return result\n",
        "issue": "Last item is skipped",
        "explanation": "range(len(items) - 1) stops before the final index.",
        "line": 3,
        "changes": ["Remove the subtraction from the loop bound."],
        "tests": "from solution import total\n\nassert total([2, 3, 4]) == 9\nassert total([7]) == 7\nassert total([]) == 0\nprint('3 sample assertions completed')\n",
        "cases": ["All items included", "Single item included", "Empty list totals zero"],
    },
    "Mutable default": {
        "code": "def add_item(value, items=[]):\n    items.append(value)\n    return items\n",
        "problem": "Calls without items unexpectedly share the same list. Each call should have its own list.",
        "fixed": "def add_item(value, items=None):\n    if items is None:\n        items = []\n    items.append(value)\n    return items\n",
        "issue": "Mutable default argument persists between calls",
        "explanation": "Python creates the default list once when the function is defined.",
        "line": 1,
        "changes": ["Use None as the default.", "Create a fresh list inside the function."],
        "tests": "from solution import add_item\n\nassert add_item('a') == ['a']\nassert add_item('b') == ['b']\nassert add_item('c', ['x']) == ['x', 'c']\nprint('3 sample assertions completed')\n",
        "cases": ["First default call is independent", "Second default call is independent", "Explicit list is preserved"],
    },
}


def find_example(code, problem):
    """Only use a canned repair if the exact exercise AND requirement match."""
    for example in EXAMPLES.values():
        if code.strip() == example["code"].strip() and problem.strip() == example["problem"]:
            return example
    return None
