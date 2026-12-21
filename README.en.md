# Cerbero

Active Directory account management for the Department of Computer Science of the
University of Salerno (Italy): online requests, staff approval, lifecycle (expiration,
notices, deactivation), self-service, resource groups and exam-lab accounts.

Status: **in development**. Built with Django, Bootstrap Italia (design-django-theme),
python-ldap, Celery + Valkey and PostgreSQL. Development needs no access to the real
directory: a disposable Samba AD DC with fake data is included. See
[CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

License: [MIT](LICENSE) (logos excluded). Maintainers: Staff DI UniSA, admin@csedu.unisa.it.
The main documentation is in Italian ([README.md](README.md)).
