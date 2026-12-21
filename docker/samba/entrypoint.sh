#!/usr/bin/env bash
# Provision a fresh, disposable AD domain and load fake data, then run samba.
# The domain lives only inside the container: a restart gives a clean domain.
set -euo pipefail

REALM="${SAMBA_REALM:-CSEDU-DEV.INTERNAL}"
DOMAIN="${SAMBA_DOMAIN:-CSEDUDEV}"
HOST="${SAMBA_HOSTNAME:-dc1}"
: "${SAMBA_ADMIN_PASSWORD:?SAMBA_ADMIN_PASSWORD is required}"
: "${SAMBA_SEED_PASSWORD:?SAMBA_SEED_PASSWORD is required}"
: "${SAMBA_SERVICE_PASSWORD:?SAMBA_SERVICE_PASSWORD is required}"
EXPORT_DIR="${SAMBA_EXPORT_DIR:-/export}"

case "${REALM,,}" in
  *.internal) ;;
  *) echo "Refusing to provision realm '${REALM}': dev realms must end in .internal" >&2; exit 1 ;;
esac

realm_lc="${REALM,,}"
base_dn="DC=${realm_lc//./,DC=}"
tls_dir=/var/lib/samba/private/tls

if [[ ! -f /var/lib/samba/private/sam.ldb ]]; then
  echo "Provisioning ${REALM} (${base_dn})"
  samba-tool domain provision \
    --realm="${REALM}" --domain="${DOMAIN}" --host-name="${HOST}" \
    --server-role=dc --dns-backend=SAMBA_INTERNAL \
    --adminpass="${SAMBA_ADMIN_PASSWORD}" \
    --option="dns forwarder = 127.0.0.1" >/tmp/provision.log 2>&1 || { cat /tmp/provision.log >&2; exit 1; }

  # Own CA + server certificate, so clients can verify LDAPS from the host too.
  mkdir -p "${tls_dir}"
  openssl req -x509 -newkey rsa:3072 -nodes -days 3650 -subj "/CN=Cerbero dev CA" \
    -keyout "${tls_dir}/ca.key" -out "${tls_dir}/ca.pem" 2>/dev/null
  openssl req -newkey rsa:3072 -nodes -subj "/CN=${HOST}.${realm_lc}" \
    -keyout "${tls_dir}/key.pem" -out "${tls_dir}/server.csr" 2>/dev/null
  printf 'subjectAltName=DNS:%s.%s,DNS:%s,DNS:samba,DNS:localhost,IP:127.0.0.1\nextendedKeyUsage=serverAuth\n' \
    "${HOST}" "${realm_lc}" "${HOST}" > "${tls_dir}/ext.cnf"
  openssl x509 -req -in "${tls_dir}/server.csr" -CA "${tls_dir}/ca.pem" -CAkey "${tls_dir}/ca.key" \
    -CAcreateserial -days 3650 -extfile "${tls_dir}/ext.cnf" -out "${tls_dir}/cert.pem" 2>/dev/null
  chmod 600 "${tls_dir}/key.pem" "${tls_dir}/ca.key"
  sed -i "/^\[global\]/a \\
\ttls enabled = yes\\
\ttls keyfile = ${tls_dir}/key.pem\\
\ttls certfile = ${tls_dir}/cert.pem\\
\ttls cafile = ${tls_dir}/ca.pem" /etc/samba/smb.conf

  if [[ "${SAMBA_SEED:-1}" == "1" ]]; then
    python3 /opt/seed/generate_ldif.py --base-dn "${base_dn}" --password "${SAMBA_SEED_PASSWORD}" \
      > /tmp/seed.ldif
    ldbmodify -H /var/lib/samba/private/sam.ldb /tmp/seed.ldif >/dev/null
    rm -f /tmp/seed.ldif
    echo "Seed loaded"

    # Service account with rights delegated ONLY on OU=Cerbero (as planned for production):
    # even a bug that bypassed Cerbero's write guard could not modify anything else.
    samba-tool user create svc-cerbero "${SAMBA_SERVICE_PASSWORD}" \
      --userou="OU=Servizio,OU=Cerbero" --description="Cerbero service account (dev)" >/dev/null
    svc_sid="$(samba-tool user show svc-cerbero --attributes=objectSid | awk '/^objectSid:/ {print $2}')"
    samba-tool dsacl set --objectdn="OU=Cerbero,${base_dn}" --sddl="(A;CI;GA;;;${svc_sid})" >/dev/null
    echo "Service account svc-cerbero delegated on OU=Cerbero"
  fi
fi

if [[ -d "${EXPORT_DIR}" ]]; then
  cp "${tls_dir}/ca.pem" "${EXPORT_DIR}/ca.pem"
  chmod 644 "${EXPORT_DIR}/ca.pem"
fi
touch /run/samba-ready
exec samba --foreground --no-process-group
