# Cerbero application image (web, worker, beat). Contains no secrets and nothing
# specific to csedu: configuration arrives at runtime (env + /run/secrets).
ARG BASE_IMAGE=ubuntu:26.04
ARG NODE_IMAGE=node:26-slim
ARG UV_IMAGE=ghcr.io/astral-sh/uv:0.11

FROM ${UV_IMAGE} AS uv

# --- 1. CSS: Bootstrap Italia with the DI colours ----------------------------------------
FROM ${NODE_IMAGE} AS assets
WORKDIR /build
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY src/cerbero/theme/scss src/cerbero/theme/scss
RUN npm run build:css

# --- 2. Python dependencies (python-ldap is compiled here) -------------------------------
FROM ${BASE_IMAGE} AS build
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      python3 python3-dev python3-venv build-essential libldap-dev libsasl2-dev ca-certificates \
 && rm -rf /var/lib/apt/lists/*
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_PYTHON=/usr/bin/python3 UV_PYTHON_DOWNLOADS=never UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/app/.venv
WORKDIR /app
COPY pyproject.toml uv.lock README.md LICENSE ./
RUN uv sync --locked --no-dev --no-install-project
COPY src src
RUN uv sync --locked --no-dev --no-editable

# --- 3. Runtime ----------------------------------------------------------------------------
FROM ${BASE_IMAGE} AS runtime
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      python3 libldap2 libsasl2-2 ca-certificates tini \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --system --uid 10001 --home /app cerbero
WORKDIR /app
COPY --from=build /app/.venv /app/.venv
COPY --from=assets /build/src/cerbero/theme/static/css /app/theme-css
COPY manage.py ./
ENV PATH=/app/.venv/bin:$PATH PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=cerbero.settings.prod DJANGO_STATIC_ROOT=/app/static
# Compiled CSS overrides the stock Bootstrap Italia file at collectstatic time.
RUN SITE=$(python3 -c "import cerbero.theme, os; print(os.path.dirname(cerbero.theme.__file__))") \
 && mkdir -p "$SITE/static/css" && cp /app/theme-css/bootstrap-italia.min.css "$SITE/static/css/" \
 && DJANGO_SECRET_KEY=build POSTGRES_PASSWORD=build CERBERO_LDAP_URI=ldaps://build \
    CERBERO_LDAP_BASE_DN=DC=build CERBERO_LDAP_MANAGED_BASE_DN=OU=x,DC=build \
    CERBERO_LDAP_UPN_SUFFIX=build python3 manage.py collectstatic --noinput -v0
USER cerbero
EXPOSE 8000
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["gunicorn", "cerbero.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--no-control-socket", "--access-logfile", "-"]
