# CLAUDE.md — rules for agents working on Cerbero

Cerbero manages the Active Directory accounts of the Department of Computer Science
(University of Salerno). A bug here can lock people out or delete their files, so the rules
below are hard rules, not preferences. When a rule blocks you, stop and report: do not look
for a workaround.

## Hard rules

1. **Everything git ignores is private.** `mise.local.toml`, `.env*`, `.dev/`, `secrets/`,
   `*.pem`, `*.key`, `var/` and anything else in `.gitignore` must never be copied into
   commits, code, tests, docs, issues, PR descriptions, commit messages or logs. Do not
   print their contents unless the user asks.
2. **The only directory you may touch is the dev Samba AD DC** (`csedu-dev.internal`,
   `ldaps://127.0.0.1:50636`, from `compose.dev.yaml`). Never connect to `csedu.unisa.it`,
   to any `*.unisa.it` host, or to the staging DC. Never start, use or depend on the UniSA
   VPN (openfortivpn). If it happens to be up, behave as if it were not.
3. **No LDAP writes outside the dev Samba DC.** All writes go through the guarded methods
   of `cerbero.directory` (`assert_writable`). Never call python-ldap write operations
   (`add`, `modify`, `delete`, `rename`, `passwd`) anywhere else, never weaken the guard,
   never widen `MANAGED_BASE_DN`, never make `CERBERO_LDAP_WRITE_ENABLED` default to true.
4. **No real data.** Never add real usernames, names, e-mails, directory exports, GPO names
   or server names to the repository. Fake data lives in `docker/samba/seed/` and is
   invented. The repository is public.
5. **No secrets in code.** Configuration comes from environment variables or `*_FILE`
   files (`cerbero/env.py`). Dev values are fake and live in `mise.local.toml`.
6. **Never touch**: `compose.prod.yaml` secrets paths, `.github/workflows/release.yml`,
   the `windows_dc` tests' skip markers, `LICENSE`, logos in `theme/static/cerbero/img/`.
   Change them only when the user explicitly asks.
7. **Tests stay green and VPN-free.** Never skip, xfail or delete a failing test to get
   green. Never mark a test `windows_dc` to dodge a Samba failure. CI must never need the VPN.
8. Do not push, tag, publish images or change GitHub settings unless the user asks.

## Commands (mise)

| Task | Command |
|---|---|
| Start services (Postgres, Valkey, Samba AD, Mailpit) | `mise run dev:up` |
| Fresh fake domain | `mise run dev:reset-ad` |
| Stop services | `mise run dev:down` |
| Django dev server (127.0.0.1:8000) | `mise run dev:server` |
| Celery worker | `mise run dev:worker` |
| All tests (unit + Samba) | `mise run test` |
| Unit tests only | `mise run test:unit` |
| Lint / format | `mise run lint` / `mise run fmt` |
| Compile the theme CSS | `mise run css` |
| Migrations | `uv run manage.py makemigrations` / `uv run manage.py migrate` |

Falco has 16 GB of RAM: run one heavy thing at a time (no parallel image builds while the
full test suite runs). Every Compose service has a `mem_limit`; keep it that way. Publish
ports on `127.0.0.1` only.

## Conventions

- Python 3.14, Django 6.1 (moving to 6.2 LTS in April 2027). Use `uv` for dependencies;
  never `pip install` into the project.
- Code, comments, commit messages, CLAUDE.md, CONTRIBUTING and SECURITY in English.
  User-facing strings in Italian, wrapped for translation (`gettext`), with English
  translations in `src/cerbero/locale/`. README.md and user docs in Italian.
- Conventional Commits, small commits, one concern each. Run `mise run lint` and
  `mise run test` before every commit; pre-commit runs ruff, uv-lock and gitleaks.
- Layout: `src/cerbero/<app>/`. Directory logic only in `directory`; audit every action
  with `cerbero.audit.services.record` (never log passwords, codes or one-time links).
- UI: Bootstrap Italia components only (design-django-theme blocks), WCAG 2.1 AA.
  `bootstrap-italia` in `package.json` must match the version shipped by design-django-theme.
- Nothing csedu-specific in code: domain, base DN, groups and hosts are settings.

## Facts about the dev domain

- Realm `CSEDU-DEV.INTERNAL`, base DN `DC=csedu-dev,DC=internal`, recreated on every
  container start. Managed subtree: `OU=Cerbero,DC=csedu-dev,DC=internal`.
- Service account `svc-cerbero` has rights delegated only on `OU=Cerbero`; writes elsewhere
  fail with insufficient access even if the guard were bypassed.
- Demo users: `admin.demo` (amministratore), `operatore.demo`, `docente.demo` (referente),
  `studente.demo`; all fake accounts share `SAMBA_SEED_PASSWORD`.
- Samba 4.23 returns the same bind sub-codes as Windows (`data 52e`, `data 773` when
  `pwdLastSet=0` and the password is right). GPO evaluation, FGPP and Recycle Bin may
  differ from Windows: such behaviour gets `windows_dc` tests, run by humans only.
