#!/usr/bin/env bash
set -euo pipefail
python -m pip install -r requirements-render.txt
test -s frontend/dist/index.html
test -n "$(find frontend/dist/assets -name '*.js' -print -quit)"
python manage.py collectstatic --noinput
python manage.py check
