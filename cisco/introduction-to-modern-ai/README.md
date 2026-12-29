# Introduction to Modern AI — a rule classifier with a measured accuracy

Forty invented messages, four categories, four keyword rules and a fallback, and an honest accuracy number against hand-written labels. No model, no API, no training: the point of the project is the measurement, not the classifier.

## What is in the box

| file | what it is |
| --- | --- |
| `data/messages.json` | 40 invented messages, each with a hand-written label |
| `data/prompts.json` | six labelled prompts, none of them run |
| `src/classify.py` | four ordered rules plus a fallback: the whole classifier is one function |
| `src/evaluate.py` | accuracy, per-category breakdown, and every failure explained |
| `tests/test_modern_ai.py` | 12 tests |

## Run it

```bash
python3 src/evaluate.py
```

Real output:

```
rules: 4 (budget 6)   messages: 40
accuracy: 37/40 = 92.5%   acceptance 80%

category     n  correct    rate
phishing    10       10    100%
spam        10       10    100%
support     10       10    100%
personal    10        9     90%

failures:
  S10  label=spam     predicted=other    rule=R6
  P10  label=phishing predicted=other    rule=R6
  M10  label=personal predicted=support  rule=R3

explained failures: 3
  S10: the message is spam, but none of the four keyword rules matched it, so it fell through to 'other'
  P10: the message is phishing, but none of the four keyword rules matched it, so it fell through to 'other'
  M10: the message is personal, but rule R3 matched a word that belongs to support, and the rules are ordered, so it decided

RESULT: PASS
```

## The three failures are the interesting part

- `S10` and `P10` were written without any of the keywords on purpose. A keyword classifier has no answer for a message that means something without saying it, and that is the honest limit of this approach.
- `M10` ("Sorry, wrong number, that error was mine") contains the word `error`, so the support rule fires before the personal rule. Ordering rules buys precision on the common case and pays for it on the rare one.

The acceptance line is 80% accuracy and three explained failures, and the run fails if either is missed. That is a much weaker claim than "the classifier works", and it is the claim the numbers support.

## What this project taught

- An accuracy number without the failures next to it is not a result. Three of forty here, each with a reason, says more than 92.5% on its own.
- Rule order is a design decision, not a detail: phishing before spam, support before personal, and each choice costs something.
- Writing the labels by hand first is what makes the measurement possible at all.

## Tests

```bash
python3 -m unittest discover -s tests    # 12 tests
```

## Requirements

Python 3.10 or newer. Standard library only.

## Interview question

**You wrote the labels yourself and then measured accuracy against them. What does that number actually prove?**

It proves the rules agree with the author's judgement on forty messages - consistency, not correctness. That is still useful: it catches the rule that was written wrong, and the per-category breakdown shows which class the rules cannot separate. What it cannot tell you is whether the labels are right, which needs a second person labelling the same messages and a measured agreement between them.
