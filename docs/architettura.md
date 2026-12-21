# Architettura e struttura del repository

| Percorso | Scopo |
|---|---|
| `src/cerbero/settings/` | Impostazioni per ambiente: `base` (comune), `dev` (falco), `test` (pytest e CI), `prod` (VM). Tutto arriva da variabili d'ambiente o da file `*_FILE`. |
| `src/cerbero/env.py` | Lettura della configurazione; i segreti `NAME_FILE` hanno la precedenza su `NAME`. |
| `src/cerbero/directory/` | Unico punto di accesso ad AD: client LDAPS, guardia sulle scritture (`guard.py`), codici di errore del bind (52e, 773…). Qui arriveranno dry-run e interruttore di sicurezza. |
| `src/cerbero/accounts/` | Login con bind LDAP, ruoli ricavati dai gruppi (anche annidati), pagine self-service. |
| `src/cerbero/account_requests/` | Richieste di account, approvazioni, referenti, link monouso di 72 ore. |
| `src/cerbero/lifecycle/` | Scadenze, avvisi a 30 e 7 giorni, disattivazione, OU Cessati, cancellazione. |
| `src/cerbero/exams/` | Laboratori, sessioni d'esame, pool di account, rotazione password, raccolta elaborati. |
| `src/cerbero/resources/` | Gruppi di risorsa e pacchetti (hpc implica render e video). |
| `src/cerbero/migration/` | Classificazione degli account esistenti, lista di lavoro DaClassificare. |
| `src/cerbero/audit/` | Registro di audit (chi, cosa, quando, IP, prima/dopo), conservato 2 anni. |
| `src/cerbero/notifications/` | Mail e template modificabili dagli amministratori. |
| `src/cerbero/theme/` | Sass di Bootstrap Italia con il rosso DI, loghi, override dei template. |
| `src/cerbero/locale/` | Traduzioni (it, en). |
| `tests/unit/` | Test senza servizi esterni. |
| `tests/samba/` | Test contro il Samba AD DC di sviluppo (marker `samba`). |
| `tests/windows_dc/` | Comportamenti che solo un DC Windows conferma (marker `windows_dc`): mai in CI. |
| `docker/samba/` | Immagine del DC di test: provisioning, certificati LDAPS, dati finti (`seed/`). |
| `docker/app/` | Immagine dell'applicazione (CSS, dipendenze, runtime non root). |
| `docker/caddy/` | Configurazione del reverse proxy di produzione. |
| `compose.dev.yaml` | Servizi di sviluppo e CI, porte solo su 127.0.0.1, `mem_limit` su tutto. |
| `compose.prod.yaml` | Produzione: immagini GHCR, segreti in `/etc/cerbero/secrets`. |
| `scripts/` | Operazioni (backup notturno del DB). |
| `.github/` | CI, rilascio su GHCR, Dependabot. |

## Dominio di sviluppo

`csedu-dev.internal` (NetBIOS `CSEDUDEV`), ricreato a ogni avvio del container. Contiene la
struttura attuale (studenti, Matematica, PersonaleDocente, PersonaleTecnico, laboratori,
CN=Users e i gruppi storici) e quella nuova sotto `OU=Cerbero` con gli shadow group,
`GG-Ricerca`/`GG-Didattica` annidati e quattro account dimostrativi (`*.demo`).
Casi limite inclusi: `USER107` maiuscolo, descrizioni `dc20`/NF/FCINF, account disattivati,
un account privilegiato (`admin.tecnico`) da non toccare mai, un membro di hpc senza render.
L'account di servizio `svc-cerbero` ha diritti delegati solo su `OU=Cerbero`, come in produzione.

## Ambienti

| Ambiente | Dominio | Scritture LDAP |
|---|---|---|
| dev (falco) e CI | `csedu-dev.internal` (Samba) | sì, solo su domini `*.internal` |
| staging | `csedu-test.internal` (DC Windows di prova, rete isolata) | sì |
| produzione | `csedu.unisa.it` | spente per 4 settimane, poi una OU alla volta |
