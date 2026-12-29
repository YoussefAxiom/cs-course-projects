# Cloud 101 — service map and three-layer design

A design document for a fictional course catalogue, plus a checker that refuses to let the design stay vague. The project asks for eight services mapped to their job, a three-layer picture, four roles with boundaries, and six decisions with the alternative that was rejected and the reason.

## What is in the box

| file | what it is |
| --- | --- |
| `design/design.json` | the design itself: 8 services, 3 layers, 4 roles, 6 decisions |
| `src/check_design.py` | checks the design against the rules and prints a report with a layer diagram |
| `tests/test_check_design.py` | 11 tests, including a broken copy for every rule |

## Run it

```bash
python3 src/check_design.py            # checks design/design.json
python3 src/check_design.py other.json # checks another design
```

Exit code `0` means every rule holds, `1` means a rule is broken, `2` means the file could not be read.

Real output:

```
# Design check - Course catalogue for a fictional training institute: browse courses, enrol, pay, watch lessons.

+--------------------------------------------------------------+
| PRESENTATION - What the student sees and clicks              |
| CloudFront, S3                                               |
+--------------------------------------------------------------+
| APPLICATION - The logic that decides and coordinates         |
| API Gateway, Cognito, Lambda                                 |
+--------------------------------------------------------------+
| DATA - Where state is kept after the request ends            |
| CloudWatch, DynamoDB, RDS                                    |
+--------------------------------------------------------------+

services: 8/8   roles: 4/4   decisions: 6/6

RESULT: PASS - every rule holds
exit=0
```

## What the checker enforces

- exactly 8 services, all with different names, each with a job described in real words;
- every service sits in one of the three layers, and no layer is left empty;
- exactly 4 roles, and every role says both what it can do and what it cannot do;
- exactly 6 decisions, each with the decision, the rejected alternative, and the reason.

The "what it cannot do" rule is the one that matters most: a role without a stated boundary is a role nobody can review.

## What this project taught

- A cloud design is a list of decisions, not a list of services. Writing the rejected alternative next to each choice is what makes the design reviewable later.
- Putting the rules in code turns "the document is finished" into a check anyone can run, and the checker caught two thin entries in my own first draft.

## Tests

```bash
python3 -m unittest discover -s tests    # 11 tests
```

## Requirements

Python 3.10 or newer. Standard library only, so `requirements.txt` has nothing to install.

## Interview question

**You require every design decision to name the alternative you rejected and why. What does that add over a decision on its own?**

A decision on its own cannot be reviewed: a reader can only agree or disagree with the outcome. Naming the rejected option and the reason turns it into a claim someone can check - "we chose managed queues over a database table because of retry semantics" can be argued with, and the argument is where a wrong assumption gets caught. It also stops the design from looking inevitable, which is how designs stop being questioned.
