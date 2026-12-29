"""Six rules, four categories, no model.

The project asks for a local classifier with at most six rules and a measured
accuracy against hand-written labels. Six is the whole budget: four rules that
name a category, one that handles a mixed case, and a fallback.
"""

from __future__ import annotations

import re

CATEGORIES = ("phishing", "spam", "support", "personal", "other")

# Ordered: the first rule that matches decides. Phishing comes first because a
# phishing message that also says "offer" is still phishing.
RULES: list[tuple[str, str, re.Pattern]] = [
    ("R1", "phishing", re.compile(r"verify your (account|identity)|confirm your (password|account|credentials|identity)|password expires|suspend", re.I)),
    ("R2", "spam", re.compile(r"limited time|buy now|prize|winner|win a|enter the draw|special offer|exclusive offer|discount|% off|claim your", re.I)),
    ("R3", "support", re.compile(r"crash|error|not working|bug|fails?|freezes?|please help", re.I)),
    ("R4", "personal", re.compile(r"see you|seeing you|dinner|birthday|thanks|mom|brother|call me|good luck|meeting|library|say hi", re.I)),
]


def classify(text: str) -> tuple[str, str]:
    """Return (category, rule id). No rule means 'other'."""
    for rule_id, category, pattern in RULES:
        if pattern.search(text):
            return category, rule_id
    return "other", "R6"


def explain(text: str) -> str:
    category, rule = classify(text)
    if rule == "R6":
        return "no rule matched, so it fell back to 'other'"
    return f"rule {rule} matched and decided '{category}'"
