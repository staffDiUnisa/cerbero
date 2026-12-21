# Contributing to Cerbero

Thanks for helping. Code and comments are in English; user-facing documentation is Italian
(with a short English README). Issues and pull requests may be in Italian or English.

## Development setup (no VPN needed)

Requirements: Docker Engine with Compose, [mise](https://mise.jdx.dev).

```sh
mise trust && mise install                      # Python 3.14, uv, Node
mise run setup:system                           # libldap/libsasl headers for python-ldap
cp mise.local.toml.example mise.local.toml      # fake, dev-only values
mise run setup                                  # uv sync, npm ci, pre-commit hooks
mise run dev:up                                 # Postgres, Valkey, Samba AD DC, Mailpit
mise run css                                    # Bootstrap Italia with the DI colours
mise run dev:server                             # http://127.0.0.1:8000
```

Fake accounts all share the password in `SAMBA_SEED_PASSWORD`; try `admin.demo`,
`operatore.demo`, `docente.demo`, `studente.demo`. Mailpit: http://127.0.0.1:58025.

## Rules

- **Branches and PRs**: `main` is protected; open a PR, CI must be green.
- **Commits**: [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`,
  `docs:`, `test:`, `refactor:`, `chore:`, `ci:`), small and focused.
- **Tests**: every change comes with tests. `mise run test` must pass; it needs no VPN.
- **Directory access** goes only through `cerbero.directory`. Writes must go through its
  guarded methods; never call python-ldap write operations elsewhere.
- **Never commit** secrets, real directory exports, real usernames or anything git ignores.
- **UI**: Bootstrap Italia components only; WCAG 2.1 AA; texts translatable (it/en).

## Releases

Tag `vX.Y.Z` on `main`: CI publishes `ghcr.io/staffdiunisa/cerbero:X.Y.Z`. Update
`CHANGELOG.md` and `softwareVersion`/`releaseDate` in `publiccode.yml` first, and validate
`publiccode.yml` (e.g. `docker run -i --rm italia/publiccode-parser-go /dev/stdin < publiccode.yml`).
