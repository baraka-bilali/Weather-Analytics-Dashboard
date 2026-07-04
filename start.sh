#!/usr/bin/env bash
# Script de démarrage — détecte Podman ou Docker et lance le projet.
set -e

cd "$(dirname "$0")"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

info()  { echo -e "${GREEN}[INFO]${NC} $1"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

# Vérifier le fichier .env
if [ ! -f .env ]; then
  warn "Fichier .env absent — copie depuis .env.example"
  cp .env.example .env
  warn "Éditez .env et renseignez WEATHER_API_KEY avant de relancer."
fi

# ── Détection de l'outil de conteneurs ──────────────────────────────────────

if command -v podman &>/dev/null && podman info &>/dev/null 2>&1; then
  CONTAINER_CMD="podman"
  info "Podman détecté"
elif command -v docker &>/dev/null && docker info &>/dev/null 2>&1; then
  CONTAINER_CMD="docker"
  info "Docker détecté"
else
  error "Aucun moteur de conteneurs disponible.

Installez l'un des packs suivants :

  Option A (recommandée — Podman, déjà partiellement installé) :
    sudo apt update
    sudo apt install -y python3-setuptools podman-compose
    ./start.sh

  Option B (Docker classique) :
    sudo apt update
    sudo apt install -y docker.io docker-compose-v2 python3-setuptools
    sudo usermod -aG docker \$USER
    newgrp docker
    ./start.sh"
fi

# ── Détection de Compose ────────────────────────────────────────────────────

run_compose() {
  local action="${1:-up --build}"

  # 1. podman-compose (recommandé avec Podman — évite le docker-compose v1 cassé)
  if [ "$CONTAINER_CMD" = "podman" ] && command -v podman-compose &>/dev/null; then
    info "Utilisation de : podman-compose $action"
    podman-compose $action
    return
  fi

  # 2. docker compose v2 (plugin natif)
  if [ "$CONTAINER_CMD" = "docker" ] && docker compose version &>/dev/null 2>&1; then
    info "Utilisation de : docker compose $action"
    docker compose $action
    return
  fi

  # 3. podman compose (peut déléguer à docker-compose v1 — dernier recours Podman)
  if [ "$CONTAINER_CMD" = "podman" ] && podman compose version &>/dev/null 2>&1; then
    warn "podman compose délègue souvent à docker-compose v1 — préférez podman-compose."
    info "Utilisation de : podman compose $action"
    podman compose $action
    return
  fi
  # 4. podman-docker + compose v2
  if command -v docker &>/dev/null && docker compose version &>/dev/null 2>&1; then
    info "Utilisation de : docker compose $action (via podman-docker)"
    docker compose $action
    return
  fi

  # 5. Ancien docker-compose v1 — nécessite python3-setuptools
  if command -v docker-compose &>/dev/null; then
    if ! python3 -c "import distutils" 2>/dev/null; then
      error "docker-compose v1.29 est cassé sur Python 3.12 (distutils manquant).

Corrigez avec :
  sudo apt install -y python3-setuptools podman-compose

Puis relancez :
  ./start.sh"
    fi
    warn "Utilisation de l'ancien docker-compose (v1) — installez podman-compose pour de meilleures performances."
    docker-compose $action
    return
  fi

  error "Aucun outil Compose trouvé.

Installez podman-compose :
  sudo apt install -y python3-setuptools podman-compose

Puis relancez :
  ./start.sh"
}

info "Démarrage du Weather Analytics Dashboard..."

# Nettoyage préventif Podman (conteneurs partiellement créés)
if [ "$CONTAINER_CMD" = "podman" ] && command -v podman-compose &>/dev/null; then
  warn "Nettoyage des conteneurs précédents (Podman)..."
  podman-compose down --remove-orphans 2>/dev/null || true
fi

echo ""
echo "============================================================"
echo "  Weather Analytics Dashboard"
echo "============================================================"
echo ""
echo "  PREMIER LANCEMENT : le build peut prendre 5 à 15 minutes."
echo ""
echo "  IMPORTANT — Ouvrez l'UNE de ces URLs (PAS seulement :5173) :"
echo ""
echo "    ★ Dashboard principal  →  http://localhost"
echo "    ★ Alternative        →  http://localhost:8080"
echo "    Frontend direct        →  http://localhost:5173"
echo "    Flower (monitoring)    →  http://localhost/flower/"
echo ""
echo "  Le port 5173 affiché dans les logs Vite est INTERNE au conteneur."
echo "  Utilisez http://localhost une fois TOUS les services démarrés."
echo ""
echo "  Si erreur Podman, exécutez d'abord : ./reset.sh"
echo ""
echo "============================================================"
echo ""
run_compose "up --build"
