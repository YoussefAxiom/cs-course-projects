# Fifteen controls for two fictional devices

Two devices, invented for this project: `laptop` (a work machine that travels) and `server` (a small machine in the studio that holds backups). Each control names the risk it answers, what to do, and how to check it without touching a real device.

| id | device | risk | control | check |
| --- | --- | --- | --- | --- |
| E01 | laptop | full disk encryption missing, so a stolen machine leaks everything | turn on disk encryption and store the recovery key off the device | read the encryption status in the settings page and photograph it |
| E02 | laptop | screen unlocks without a secret in a shared room | require a password after one minute of sleep | close the lid, wait, open it and confirm it asks for the password |
| E03 | laptop | software stays unpatched for months | enable automatic security updates and reboot weekly | read the last update date in the update history |
| E04 | laptop | a malicious USB stick runs on insert | disable autorun and block unknown USB storage by policy | plug a test stick in and confirm it is not mounted |
| E05 | laptop | local admin rights used for daily work | keep the daily account as a standard user and use a separate admin account | list the account groups of the daily user |
| E06 | laptop | browser saves passwords in an unprotected store | use the password manager and turn off browser saving | read the browser password settings page |
| E07 | laptop | firewall off after a hotel network | keep the host firewall on for public networks | read the firewall profile for the current network |
| E08 | laptop | no way to know it was compromised | enable the audit log for logins and USB events | read the audit policy and one generated event |
| E09 | server | SSH open to the whole network | restrict SSH to the office subnet only | read the firewall rules and count the allowed sources |
| E10 | server | password logins allow brute force | allow key-only SSH and disable password authentication | read the sshd configuration line for password authentication |
| E11 | server | an unpatched service listens on a public port | patch monthly and close every port that is not needed | compare the listening ports with the documented list |
| E12 | server | root account used directly | deny direct root login and require sudo per command | read the sshd setting and one sudo log line |
| E13 | server | backups unencrypted on the same disk | encrypt the backup volume and keep one copy off the machine | read the backup configuration and the mount options |
| E14 | server | nobody notices a failed backup | alert on backup failure instead of checking by hand | read the alert rule and trigger a test failure |
| E15 | server | logs lost when the disk fills | rotate logs weekly and cap the log directory size | read the rotation policy and the current disk usage |
