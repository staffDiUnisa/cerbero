# Cerbero

Gestione degli account Active Directory del Dipartimento di Informatica dell'Università
degli Studi di Salerno: richiesta online, approvazione dello staff tecnico, ciclo di vita
(scadenze, avvisi, disattivazione), self-service, gruppi di risorsa e account d'esame.

> Stato: **in sviluppo**. La messa in produzione è prevista per l'estate 2027.
> English: [README.en.md](README.en.md).

## Principi

- Cerbero scrive **solo** nel sotto-albero `OU=Cerbero` della directory, con un account di
  servizio a privilegi delegati; tutto il resto, account privilegiati compresi, è in sola lettura.
- Scritture solo via LDAPS, prova a vuoto delle operazioni massive, interruttore di sicurezza,
  registro di audit con valori prima e dopo.
- Nessun dato dell'ateneo nel codice: dominio, base DN e server si configurano per ambiente.

## Tecnologie

Django 6.1 (6.2 LTS prima del lancio) · [design-django-theme](https://github.com/italia/design-django-theme)
e [Bootstrap Italia](https://italia.github.io/bootstrap-italia/) · python-ldap · Celery + Valkey ·
PostgreSQL · Caddy · Docker Compose.

## Sviluppo

Non serve la VPN: l'ambiente di sviluppo include un domain controller **Samba AD di test**
(`csedu-dev.internal`) con dati finti. Istruzioni in [CONTRIBUTING.md](CONTRIBUTING.md);
struttura del progetto in [docs/architettura.md](docs/architettura.md);
installazione in produzione in [docs/deploy.md](docs/deploy.md).

## Segnalazioni di sicurezza

Vedi [SECURITY.md](SECURITY.md).

## Licenza

[MIT](LICENSE), © Università degli Studi di Salerno. I loghi del Dipartimento e dell'Ateneo
sono esclusi dalla licenza. Manutenzione: Staff DI UniSA, admin@csedu.unisa.it.
