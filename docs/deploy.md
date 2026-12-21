# Installazione in produzione (VM Proxmox)

Bozza: da completare prima del lancio.

1. Docker Engine con Compose sulla VM; checkout del repository in `/opt/cerbero`
   (servono `compose.prod.yaml` e `docker/caddy/`).
2. `/etc/cerbero/cerbero.env` (non segreto), per esempio:
   ```
   DJANGO_ALLOWED_HOSTS=cerbero.di.unisa.it
   DJANGO_CSRF_TRUSTED_ORIGINS=https://cerbero.di.unisa.it
   CERBERO_LDAP_URI=ldaps://<dc>.csedu.unisa.it
   CERBERO_LDAP_BASE_DN=DC=csedu,DC=unisa,DC=it
   CERBERO_LDAP_MANAGED_BASE_DN=OU=Cerbero,DC=csedu,DC=unisa,DC=it
   CERBERO_LDAP_UPN_SUFFIX=csedu.unisa.it
   CERBERO_LDAP_BIND_DN=svc-cerbero@csedu.unisa.it
   CERBERO_LDAP_CA_CERT_FILE=/etc/cerbero/ldap-ca.pem
   CERBERO_LDAP_WRITE_ENABLED=false
   EMAIL_HOST=<mailer DI>
   ```
3. Segreti, uno per file, `root:root` e permessi `600`, in `/etc/cerbero/secrets/`:
   `django_secret_key`, `postgres_password`, `ldap_bind_password`, `smtp_password`.
4. CA dei DC in `/etc/cerbero/ldap-ca.pem`.
5. Avvio: `CERBERO_VERSION=X.Y.Z CERBERO_HOSTNAME=cerbero.di.unisa.it docker compose -f compose.prod.yaml --profile ops run --rm migrate`
   poi `... up -d`.
6. Superuser di emergenza (solo da riga di comando):
   `docker compose -f compose.prod.yaml exec web python3 manage.py createsuperuser`.
7. Backup notturno: timer systemd che esegue `scripts/backup-db.sh`.
