# Security policy

Cerbero manages accounts in an Active Directory: please report vulnerabilities privately.

## Reporting a vulnerability

- Preferred: GitHub **Private Vulnerability Reporting** on this repository
  (Security → Report a vulnerability).
- Alternatively: e-mail **Staff DI UniSA** at admin@csedu.unisa.it.

Do not open public issues for security problems. Please include steps to reproduce and the
affected version or commit. We aim to acknowledge reports within 5 working days.

## Supported versions

Only the latest release receives security fixes while the project is in development.

## Scope notes

- The Samba AD DC in `docker/samba/` is a disposable development fixture with fake data and
  well-known dev passwords. It is not part of any deployment.
- Never include real usernames, directory exports or credentials in reports or issues.
