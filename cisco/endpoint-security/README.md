# Endpoint Security — a synthetic log, eight events, fifteen controls

A 300-line endpoint log with eight planted events, an analyser that reports each one with the line number it came from, fifteen controls for two fictional devices, and three open questions written down instead of guessed.

## What is in the box

| file | what it is |
| --- | --- |
| `src/make_log.py` | writes the 300-line synthetic log with ten planted lines carrying eight events |
| `src/analyze.py` | finds the events and prints a report with line numbers and severities |
| `src/check_docs.py` | checks the controls table (15 rows, both devices) and the open questions (3) |
| `docs/controls.md` | fifteen controls for a laptop and a server, each with the risk, the control and how to check it |
| `docs/open-questions.md` | three questions this project could not answer |
| `tests/test_endpoint_security.py` | 19 tests |

## Run it

```bash
python3 src/make_log.py
python3 src/analyze.py
python3 src/check_docs.py
```

Real output:

```
lines scanned: 300
findings: 8

 line  severity rule                  what
   37  HIGH     SSH-BRUTE-FORCE       3 failed logins from 203.0.113.44 (lines 37-39)
   40  HIGH     LOGIN-AFTER-FAILURES  successful login as deploy from 203.0.113.44, after failures from the same address
  118  MEDIUM   USB-DEVICE-ATTACHED   an unknown USB device was attached
  121  MEDIUM   USB-STORAGE           a USB mass storage device was attached
  204  HIGH     ROOT-USER-CREATED     new account svc_backup with UID 0 and GID 0
  256  HIGH     AV-UPDATES-DISABLED   antivirus database updates were disabled
  262  HIGH     FIREWALL-CLEARED      the host firewall rules were cleared at runtime
  289  MEDIUM   ROOT-SHELL-VIA-SUDO   an interactive root shell was opened through sudo
```

```
RESULT: PASS - 15 controls across both devices, 3 open questions
```

## Why line numbers matter

A finding you cannot point at is a rumour. Every row in the report names the line it came from, so a reader can open the log and see the same thing. The brute-force finding points at the first of its three failed logins and says so in the text, and the tests check that the reported line numbers match the planted ones.

Everything is local and synthetic: the log is generated, the devices are fictional, and nothing touches a real machine or a real sample.

## What this project taught

- The most useful detections are boring and specific: a login that succeeds after three failures from the same address, an account created with UID 0, antivirus updates switched off.
- A control list is only real if each row says how to check it. "Turn on encryption" is a wish; "read the encryption status in the settings page" is a control.
- Writing the three open questions down was more useful than pretending the list was complete.

## Tests

```bash
python3 -m unittest discover -s tests    # 19 tests
```

## Requirements

Python 3.10 or newer. Standard library only.

## Interview question

**Why write down three open questions instead of answering them?**

Because an invented answer in a security document is worse than a stated gap. The questions here could not be settled from the material available, and guessing would produce a controls table that looks complete and is wrong in exactly the places nobody checked. Writing them down keeps the uncertainty visible and gives the next person something to close.
