# Status

| item | status | evidence |
| --- | --- | --- |
| Thirteen course projects | done | eight AWS Educate and five Cisco folders, each with code, tests, an English and an Arabic README and a requirements file |
| Tests | done, 173 | counted by running all 13 suites on 29 December 2026: 11, 11, 15, 19, 9, 10, 13, 11, 17, 19, 12, 13, 13 - all passing |
| CI | done | `.github/workflows/ci.yml` |
| Interview question per course | done | one question with its answer at the end of every project README |
| Small working project per course | done | each folder runs offline: a script with a result you can check, not a document alone |
| Courses with certificates | **not here** | these thirteen courses end in a badge or a completion record, which lives in its own repository |
| LinkedIn | **not done here** — the LinkedIn account is handled by another agent | hand over: this repository and the per-course badge links |

## Mastery

| level | state | evidence |
| --- | --- | --- |
| Uploaded | done | this repository |
| Explained | done | every project README says what it does, how to run it and why it is designed that way |
| Practiced | yes | the exercise solutions and tests in this repository |
| Mastered | **not recorded** | needs evidence beyond the level above, and the cell stays empty without it |

## What each project is

| folder | project | what you can check |
| --- | --- | --- |
| `aws-educate/cloud-101` | service map and three-layer design | `src/check_design.py`, 11 tests |
| `aws-educate/compute` | instance state machine and a simulated day | `src/simulate.py`, 11 tests |
| `aws-educate/cloud-operations` | local operations room with alert rules | `src/ops.py`, 15 tests |
| `aws-educate/networking` | VPC on paper with CIDR arithmetic | `src/evaluate.py`, 19 tests |
| `aws-educate/databases` | local database, twelve queries, restore test | `src/backup.py`, 9 tests |
| `aws-educate/serverless` | queue, function and dead letter queue | `src/queue_sim.py`, 10 tests |
| `aws-educate/generative-ai` | prompt notebook with criteria and risks | `src/check_prompts.py`, 13 tests |
| `aws-educate/machine-learning-foundations` | gradient descent pipeline with reproducibility check | `src/train.py`, 11 tests |
| `cisco/cyber-threat-management` | policy, risk register and five-stage response | `src/risk.py`, 17 tests |
| `cisco/endpoint-security` | synthetic log, eight events, fifteen controls | `src/analyze.py`, 19 tests |
| `cisco/introduction-to-modern-ai` | rule classifier with measured accuracy | `src/evaluate.py`, 12 tests |
| `cisco/network-defense` | layered defence and event triage | `src/triage.py`, 13 tests |
| `cisco/networking-basics` | home and office network on paper | `src/connections.py`, 13 tests |
