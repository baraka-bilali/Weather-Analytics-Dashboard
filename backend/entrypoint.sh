#!/bin/bash
set -e

echo "Waiting for PostgreSQL..."
while ! python -c "
import socket, os
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1)
try:
    s.connect((os.environ.get('POSTGRES_HOST', 'postgres'), int(os.environ.get('POSTGRES_PORT', 5432))))
    s.close()
    exit(0)
except Exception:
    exit(1)
" 2>/dev/null; do
  sleep 1
done
echo "PostgreSQL is ready."

echo "Waiting for Redis..."
while ! python -c "
import socket, os
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1)
try:
    host = os.environ.get('REDIS_HOST', 'redis')
    s.connect((host, 6379))
    s.close()
    exit(0)
except Exception:
    exit(1)
" 2>/dev/null; do
  sleep 1
done
echo "Redis is ready."

python manage.py migrate --noinput
python manage.py seed_cities 2>/dev/null || true

exec "$@"
