import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from classify import CATEGORIES, RULES, classify  # noqa: E402
from evaluate import ACCEPTANCE, EXPLAINED_FAILURES, evaluate, load  # noqa: E402


class RuleTests(unittest.TestCase):
    def test_at_most_six_rules(self):
        self.assertLessEqual(len(RULES), 6)

    def test_every_rule_names_a_real_category(self):
        for _rule_id, category, _pattern in RULES:
            self.assertIn(category, CATEGORIES)

    def test_phishing_wins_over_spam_when_both_match(self):
        category, rule = classify("Special offer: verify your account to claim your prize")
        self.assertEqual(category, "phishing")
        self.assertEqual(rule, "R1")

    def test_an_unknown_message_falls_back_to_other(self):
        self.assertEqual(classify("the weather is fine today"), ("other", "R6"))

    def test_support_and_personal_are_separated(self):
        self.assertEqual(classify("the app crashes on start")[0], "support")
        self.assertEqual(classify("see you at dinner")[0], "personal")


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.messages = load(ROOT / "data" / "messages.json")["messages"]
        self.result = evaluate(self.messages)

    def test_forty_messages(self):
        self.assertEqual(len(self.messages), 40)

    def test_accuracy_meets_the_acceptance_line(self):
        self.assertGreaterEqual(self.result["accuracy"], ACCEPTANCE)

    def test_at_least_three_failures_are_available_to_explain(self):
        self.assertGreaterEqual(len(self.result["failures"]), EXPLAINED_FAILURES)

    def test_every_category_is_covered(self):
        self.assertEqual(set(self.result["per_category"]), {"spam", "phishing", "support", "personal"})

    def test_the_result_is_reproducible(self):
        self.assertEqual(evaluate(self.messages)["accuracy"], self.result["accuracy"])

    def test_a_wrong_label_lowers_the_score(self):
        broken = [dict(message) for message in self.messages]
        broken[0]["label"] = "personal"
        self.assertLess(evaluate(broken)["accuracy"], self.result["accuracy"])

    def test_prompts_are_labelled_but_unrun(self):
        prompts = load(ROOT / "data" / "prompts.json")
        self.assertEqual(len(prompts["prompts"]), 6)
        for prompt in prompts["prompts"]:
            self.assertIn(prompt["expected"], CATEGORIES)
            self.assertNotIn("result", prompt)


if __name__ == "__main__":
    unittest.main()
