# Backup and Access Policy (fictional)

A one-page policy for the fictional studio network this project is about. Written as the project asks: a policy page, not a handbook.

## 1. Purpose

Say who may reach the studio machines and the backups, and what has to be true before that access is granted or kept.

## 2. Scope

In scope: the office VLAN, the laptop that travels, the server that holds the backups, and the accounts used on them.

Out of scope, deliberately: **section 2.4 of the course material is not covered here, neither as reading nor as practice.** Nothing in this policy depends on it, and the risk register does not score it.

## 3. Rules

1. Backups must be encrypted before they leave the machine, and one copy must live off site.
2. A restore must be tested once a month, and the test is recorded with its date and result.
3. A new admin account needs two people: one to request, one to approve.
4. Access must be reviewed every quarter, and every account that nobody claimed must be removed.
5. A lost device must be reported the same day, and the disk encryption key must be rotated.

## 4. Roles

- **Owner**: approves admin accounts and reads the quarterly review.
- **Operator**: runs the backups and the monthly restore test.
- **Reviewer**: checks the restore record and the access list, and signs the quarter off.

## 5. Review

This policy is reviewed twice a year, or after any incident that changes what the rules assume.
