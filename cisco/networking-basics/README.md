# Networking Basics — a home and office network on paper

Two subnets, twelve addresses, one router, two switches, and eight expected-connection cases. The project asks for a design with no address conflicts and a table of what should connect to what, without running a single scan. That is exactly what this does: arithmetic and a rule table.

## What is in the box

| file | what it is |
| --- | --- |
| `design/network.json` | the two subnets, twelve devices, eight rules and eight connection cases |
| `src/plan.py` | checks the address plan and draws the topology |
| `src/connections.py` | answers the eight cases from the rules, first match wins |
| `tests/test_networking_basics.py` | 13 tests |

## Run it

```bash
python3 src/plan.py --topology     # check the plan and print the tree
python3 src/connections.py         # 8 expected-connection cases
```

Real output:

```
RESULT: PASS - 12 addresses, no duplicates, no network or broadcast addresses, a gateway in each subnet

8/8 cases match the design
```

The topology the checker prints:

```
internet
   |
 router (192.168.10.1)
   +-- VLAN 10  home-lan  192.168.10.0/27
       +-- switch-home (192.168.10.2)
       +-- laptop-home (192.168.10.10)
       ...
   +-- VLAN 20  office-lan  192.168.10.32/27
       +-- switch-office (192.168.10.33)
       +-- workstation (192.168.10.40)
       ...
```

## The mistake the checker caught

My first version put the office gateway at `192.168.10.33` and gave that address to nobody, because the router only held the home-side address. The check failed with `office-lan: no device holds the gateway address 192.168.10.33`. The fix was to make the upstairs switch the layer-3 gateway for the office VLAN, which is what a small two-switch setup actually does.

## What this project taught

- Address conflicts are cheap to catch and expensive to find later. Three checks (`inside the subnet`, `used twice`, `network or broadcast address`) catch every one of them.
- Two `/27` blocks fit inside the same `/24` without overlapping, which is the whole reason a home and a small office can share one router.
- A rule table with a reason per row is what makes "who can reach the printer" answerable without plugging anything in.

## Tests

```bash
python3 -m unittest discover -s tests    # 13 tests
```

## Requirements

Python 3.10 or newer. Standard library only.

## Interview question

**Why does the connection table use first match wins instead of "most specific rule"?**

Because the order is then visible in the file and can be reasoned about without comparing every rule. First match is how packet filters actually behave, so a table that evaluates in order matches the device it describes; "most specific wins" requires a definition of specificity that two people will disagree about, and the disagreement surfaces as a connectivity bug nobody can reproduce.
