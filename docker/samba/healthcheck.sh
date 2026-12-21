#!/usr/bin/env bash
# Healthy once provisioning is done and LDAPS answers.
set -euo pipefail
[[ -f /run/samba-ready ]]
timeout 4 openssl s_client -connect 127.0.0.1:636 -brief </dev/null >/dev/null 2>&1
