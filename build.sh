#!/usr/bin/env bash
# Script de build para Render.com

set -o errexit  # salir si hay error

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py seed_sinergia
