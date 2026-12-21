# Samba AD domain controller for development and CI ONLY.
# Never point this image at real data: it provisions a throwaway domain
# (default realm CSEDU-DEV.INTERNAL) with fake accounts at every start.
ARG BASE_IMAGE=ubuntu:26.04
FROM ${BASE_IMAGE}

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      samba-ad-dc samba-ad-provision winbind ldb-tools openssl python3 \
      ca-certificates tini \
 && rm -rf /var/lib/apt/lists/* \
 && rm -f /etc/samba/smb.conf

COPY seed/ /opt/seed/
COPY entrypoint.sh healthcheck.sh /usr/local/bin/
RUN chmod 0755 /usr/local/bin/entrypoint.sh /usr/local/bin/healthcheck.sh

EXPOSE 636
HEALTHCHECK --interval=5s --timeout=5s --start-period=120s --retries=30 \
  CMD /usr/local/bin/healthcheck.sh
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/entrypoint.sh"]
