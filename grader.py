"""Marks an agent's answer against the answer key."""


def simplify(item):
    """Turn one item into a tuple, ignoring capital letters and extra spaces."""
    company = str(item.get("company", "")).strip().lower()
    kind = str(item.get("type", "")).strip().lower()
    date = str(item.get("date", "")).strip()
    return (company, kind, date)


def grade(agent_answer, correct_answer):
    """Compare two lists of items and say what is missing or wrong."""
    agent_items = [simplify(item) for item in agent_answer]
    correct_items = [simplify(item) for item in correct_answer]

    missing = [item for item in correct_items if item not in agent_items]
    wrong = [item for item in agent_items if item not in correct_items]
    has_repeats = len(agent_items) != len(set(agent_items))

    passed = not missing and not wrong and not has_repeats
    return {"passed": passed, "missing": missing, "wrong": wrong}
