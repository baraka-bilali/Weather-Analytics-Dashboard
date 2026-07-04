#!/usr/bin/env bash
# Nettoie les conteneurs Podman/Docker cassés et relance proprement.
set -e
cd "$(dirname "$0")"

echo "=== Nettoyage des conteneurs existants ==="

if command -v podman-compose &>/dev/null; then
  podman-compose down --remove-orphans 2>/dev/null || true
elif command -v docker &>/dev/null; then
  docker compose down --remove-orphans 2>/dev/null || true
fi

for name in weather_postgres weather_redis weather_backend \
  weather_celery_worker_1 weather_celery_worker_2 weather_celery_worker_3 \
  weather_celery_beat weather_flower weather_frontend weather_nginx; do
  podman rm -f "$name" 2>/dev/null || docker rm -f "$name" 2>/dev/null || true
done

echo "=== Nettoyage terminé ==="
echo "Relancez avec : ./start.sh"
