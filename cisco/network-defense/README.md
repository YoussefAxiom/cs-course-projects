# Network Defense — a layered defence, ten rules, twenty reviewed events

Five layers, ten access rules with a reason each, five cases each answered by a named control, and a review of twenty synthetic events. All of it on paper: nothing is applied to a device, nothing is scanned, and no code is analysed.

## What is in the box

| file | what it is |
| --- | --- |
| `design/defence.json` | five layers with controls, ten rules, five cases |
| `data/events.json` | twenty invented events with the verdict each one should get |
| `src/defence.py` | checks the design and draws the layered picture |
| `src/triage.py` | reviews the twenty events and counts them |
| `tests/test_network_defence.py` | 13 tests |

## Run it

```bash
python3 src/defence.py      # check the design and draw it
python3 src/triage.py       # review the twenty events
```

Real output:

```
rules: 10   cases: 5
RESULT: PASS - five layers, ten justified rules, five cases each answered by a named control
```

```
counts: allowed 8, denied 5, investigate 7
RESULT: PASS - 20 events reviewed, each with a verdict and the layer that decided it
```

## The layers

| layer | what it decides |
| --- | --- |
| perimeter | what may enter from the internet |
| network | what may move between the VLANs |
| host | what a machine may do once it is running |
| data | who may read what is stored |
| people | who is allowed to do what, and how that is checked |

A case is only accepted if it names a control that exists in one of those layers. That rule is what stops the design from turning into a wish list: "we would notice" is not a control, "two-person approval for new admin accounts" is.

## What this project taught

- Defence in depth is a claim you can check: for each case, which layer stops it. When two cases were answered by the same layer, it showed where the design leaned on one control.
- Seven of the twenty events are "investigate", not "allowed" or "denied", which is the honest answer for a USB stick or a disabled antivirus. A review that only has allow and deny is hiding the part that needs a person.
- Writing the reason next to each rule is what makes the rule reviewable a month later, and the checker refuses anything shorter than five words.

## Tests

```bash
python3 -m unittest discover -s tests    # 13 tests
```

## Requirements

Python 3.10 or newer. Standard library only.

## Interview question

**Every access rule carries a reason. Why is that a security requirement and not documentation?**

Because a rule without a reason cannot be safely removed, and rules that cannot be removed accumulate until the policy is unreadable and nobody knows what is still needed. The reason is what lets the next person decide whether the rule still applies when the system changes. In an audit it is also the difference between "we allow this because of X" and "we do not know why this is open".
