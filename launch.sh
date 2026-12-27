#!/usr/bin/env bash
set -euo pipefail
: "${RENDER_EXTERNAL_HOSTNAME:?Missing Render service hostname}"
: "${APP_HOSTED:?Set APP_HOSTED to 1}"
test "$APP_HOSTED" = 1
python manage.py migrate --noinput
python manage.py setup_owner
unset ADMIN_PASSWORD
python manage.py check_sla
if gunicorn --help | grep -q -- "--no-control-socket"; then
    export GUNICORN_CMD_ARGS="--no-control-socket"
fi
exec gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-10000}" --workers 1 --threads 3 --timeout 90
