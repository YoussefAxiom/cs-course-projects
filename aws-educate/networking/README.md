# Getting Started with Networking — a VPC on paper

A virtual VPC design with two subnets, CIDR arithmetic worked by hand in code, eight access rules with a reason each, and ten paper tests that say what should be allowed and what should not. Nothing opens a socket: the whole project is arithmetic and tables, which is the point, because a network can be reviewed before it exists.

## What is in the box

| file | what it is |
| --- | --- |
| `design/vpc.json` | the VPC, its two subnets, and eight access rules with a reason on every rule |
| `design/cases.json` | ten paper tests: a source address, a port, the expected answer and why |
| `src/cidr.py` | block arithmetic: usable range, containment, overlap, splitting |
| `src/check_design.py` | checks the design and draws it |
| `src/evaluate.py` | decides each paper test from the rules and compares it with the expected answer |
| `tests/test_networking.py` | 19 tests |

## Run it

```bash
python3 src/check_design.py --rules   # check the design and print the rule table
python3 src/evaluate.py               # 10 paper tests, exit 1 on any mismatch
```

Real output:

```
VPC 10.0.0.0/16  (course-catalogue-vpc, eu-west-1)
  +------------------------------------------------------------------+
  | public-web [public] 10.0.1.0/24                                   |
  | load balancer and the static front end                            |
  | usable 10.0.1.1 - 10.0.1.254 (254 hosts)                          |
  +------------------------------------------------------------------+
  | private-app [private] 10.0.2.0/24                                 |
  | application instances and the database                            |
  | usable 10.0.2.1 - 10.0.2.254 (254 hosts)                          |
  +------------------------------------------------------------------+

RESULT: PASS - subnets fit, nothing overlaps, every rule has a reason
```

And the paper tests: `10/10 cases match the design`.

## The rules, and why the order matters

The list is ordered like a firewall: first match wins. `R3` allows SSH from the public subnet and sits above `R4`, which denies SSH from the internet, so the narrow allow beats the broad deny. When I first wrote the evaluator with "deny always wins", the design's own test `T4` failed, and the fix was to make the ordering explicit instead of hiding it in the code.

## What this project taught

- CIDR is not hard, it is just easy to get wrong quietly. Writing the arithmetic down means a reviewer can check `10.0.2.0/24` in ten seconds instead of trusting it.
- A rule without a reason is a rule nobody dares delete. The checker refuses a rule whose `why` is shorter than four words.
- The design check catches the classic mistakes on its own: a subnet outside the VPC, overlapping subnets, SSH or a database port open to `0.0.0.0/0`.

## Tests

```bash
python3 -m unittest discover -s tests    # 19 tests
```

## Requirements

Python 3.10 or newer. Standard library only.

## Interview question

**Why design a VPC on paper before creating one?**

Because the expensive mistakes in networking are arithmetic, and arithmetic is free to check. Overlapping CIDR blocks, a subnet with no room for its addresses, a rule that admits more than intended - all of these can be found by a script over a JSON file in a second, and all of them are painful to find after resources exist. Paper design is not a substitute for testing; it is the cheapest part of it.
