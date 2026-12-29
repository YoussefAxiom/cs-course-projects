# Cyber Threat Management — a policy, a scored risk register, a five-stage response

A one-page policy, five risks scored as likelihood x impact with a control and an owner each, and a five-stage response to a fictional exercise with five pieces of evidence preserved. Section 2.4 of the course material is out of scope, in reading and in practice, and the policy says so.

## What is in the box

| file | what it is |
| --- | --- |
| `docs/policy.md` | the policy page: purpose, scope, rules, roles, review, and the explicit exclusion |
| `data/risks.json` | five risks with likelihood, impact, control and owner |
| `data/response.json` | the five-stage response with a time and evidence for each stage |
| `src/risk.py` | scores and ranks the register, and checks it |
| `src/response.py` | walks the response and checks the evidence |
| `src/check_policy.py` | checks the policy has its sections and its out-of-scope note |
| `tests/test_threat_management.py` | 17 tests |

## Run it

```bash
python3 src/risk.py
python3 src/response.py
python3 src/check_policy.py
```

Real output:

```
id   L  I  score  band       owner     risk
R2   2  5     10  medium     operator  The backups turn out to be unusable when they are needed
R4   2  5     10  medium     owner     An extra admin account is created quietly
R1   3  5     15  high       owner     A lost laptop exposes the studio's data
...
RESULT: PASS - five risks, each scored, owned and answered by a control
```

```
RESULT: PASS - five stages in order, 5 pieces of evidence preserved
RESULT: PASS - five sections, an explicit out-of-scope note naming section 2.4, and rules written as obligations
```

## Scoring, and why an owner is part of it

`likelihood x impact` on a 1-5 scale puts each risk in a band, and the register is ranked by score. The checker also refuses a risk whose owner is not one of the three roles, because a risk with no owner is a risk nobody is doing anything about.

The five-stage response follows identify, contain, eradicate, recover, review, and every stage has to keep a piece of evidence. A stage with no evidence fails the check: "we contained it" is not a record.

## What this project taught

- Scoring forces an argument you can lose. Writing `likelihood 3, impact 5` next to "a lost laptop" made me defend both numbers instead of saying "high".
- Evidence is the part of an incident response that is usually missing. Naming one artifact per stage, up front, is what makes the response reviewable.
- An explicit out-of-scope line is worth more than a vague scope: section 2.4 is named, excluded, and nothing in the register depends on it.

## Tests

```bash
python3 -m unittest discover -s tests    # 17 tests
```

## Requirements

Python 3.10 or newer. Standard library only.

## Interview question

**Why score risk as likelihood times impact instead of one severity label?**

Because a single label hides the argument. Two risks both called "high" can be one that is certain and survivable and one that is unlikely and fatal, and they need different controls. Splitting the score into two factors that people can disagree with separately makes the register reviewable: someone can accept the impact and challenge the likelihood, which is a conversation a single label prevents.
