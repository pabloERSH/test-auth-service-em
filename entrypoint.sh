#!/bin/sh

echo "Applying database migrations..."
python manage.py migrate --noinput
python manage.py createsuperadmin

mkdir -p /app/logs

echo "Starting server..."
exec "$@"