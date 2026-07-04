# Weather Analytics Dashboard

Plateforme météo intelligente démontrant la **parallélisation des tâches** avec **Celery + Redis**, une API **Django REST**, un frontend **React**, une intégration **Supabase** optionnelle, et une infrastructure **conteneurisée** (Docker / Podman).

> Projet universitaire — prêt pour soutenance et partage sur GitHub.

---

## Sommaire

- [Présentation](#présentation)
- [Pourquoi une base de données si on a des APIs ?](#pourquoi-une-base-de-données-si-on-a-des-apis-)
- [Démarrage rapide](#démarrage-rapide)
  - [Windows](#windows)
  - [Linux / Ubuntu](#linux--ubuntu)
- [Accéder au dashboard](#accéder-au-dashboard)
- [Architecture](#architecture)
- [Parallélisation Celery](#parallélisation-celery)
- [Intégration Supabase](#intégration-supabase)
- [Stack technique](#stack-technique)
- [API REST](#api-rest)
- [Structure du projet](#structure-du-projet)
- [Variables d'environnement](#variables-denvironnement)
- [Commandes utiles](#commandes-utiles)
- [Dépannage](#dépannage)

---

## Présentation

Lorsqu'un utilisateur recherche une ville (ex: **Kinshasa**), l'application **ne traite jamais la météo dans la requête HTTP**. Elle :

1. Crée un rapport en base **PostgreSQL**
2. Envoie **7 tâches Celery** dans **Redis**
3. Les **3 workers** les exécutent **en parallèle**
4. Un **chord** agrège les résultats
5. Le frontend affiche la progression en temps réel

---

## Pourquoi une base de données si on a des APIs ?

L'API OpenWeatherMap et PostgreSQL ne remplissent pas le même rôle :

| Rôle | OpenWeatherMap (API externe) | PostgreSQL (votre base) |
|------|------------------------------|-------------------------|
| Données | Météo en temps réel, à la demande | Rapports, historique, état des tâches |
| Durée de vie | Éphémère (chaque appel = un snapshot) | Persistant (jours, semaines…) |
| Contrôle | Quotas, latence, indisponibilité | Vous décidez quoi stocker et combien de temps |

Dans ce projet, la base sert à :

- **Coordonner les 7 tâches Celery** exécutées en parallèle
- **Suivre la progression** (polling frontend sans rappeler l'API météo)
- **Conserver l'historique** des recherches
- **Stocker les calculs propres** (indice de confort, résumé naturel)
- **Éviter de surcharger** l'API externe à chaque rafraîchissement

> **Redis** gère la file d'attente Celery (messages temporaires). **PostgreSQL** conserve les données métier (rapports, villes, historique).

---

## Démarrage rapide

### Prérequis communs

| Prérequis | Lien |
|-----------|------|
| Clé API OpenWeatherMap (gratuite) | https://openweathermap.org/api |
| Git | https://git-scm.com/ |
| (Optionnel) Projet Supabase | https://supabase.com |

> La clé API peut mettre **jusqu'à 2 h** à s'activer après inscription.

---

### Windows

#### 1. Installer Docker Desktop

1. Téléchargez **Docker Desktop** : https://www.docker.com/products/docker-desktop/
2. Installez et **redémarrez** Windows si demandé
3. Lancez Docker Desktop et attendez l'icône **verte** (Docker running)
4. (Recommandé) Activez **WSL 2** dans les paramètres Docker Desktop

#### 2. Cloner le projet

**PowerShell ou CMD :**

```powershell
git clone https://github.com/VOTRE_USERNAME/weather-analytics-dashboard.git
cd weather-analytics-dashboard
```

#### 3. Configurer l'environnement

```powershell
copy .env.example .env
notepad .env
```

Modifiez au minimum :

```env
WEATHER_API_KEY=votre_cle_openweathermap
```

#### 4. Lancer le projet

**Double-cliquez sur `start.bat`** ou exécutez :

```powershell
.\start.bat
```

**Ou manuellement :**

```powershell
docker compose up --build
```

> **Premier lancement :** le build prend **5 à 15 minutes**. Ne fermez pas le terminal.

---

### Linux / Ubuntu

#### 1. Installer les outils

**Option A — Docker (recommandé pour les débutants) :**

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
sudo usermod -aG docker $USER
newgrp docker
```

**Option B — Podman (Ubuntu avec podman-docker) :**

```bash
sudo apt update
sudo apt install -y python3-setuptools podman-compose
```

#### 2. Cloner le projet

```bash
git clone https://github.com/VOTRE_USERNAME/weather-analytics-dashboard.git
cd weather-analytics-dashboard
```

#### 3. Configurer l'environnement

```bash
cp .env.example .env
nano .env   # ou votre éditeur préféré
```

```env
WEATHER_API_KEY=votre_cle_openweathermap
```

#### 4. Lancer le projet

```bash
chmod +x start.sh
./start.sh
```

**Ou avec Podman :**

```bash
podman-compose up --build
```

**Ou avec Docker :**

```bash
docker compose up --build
```

---

## Accéder au dashboard

### Quand ouvrir le navigateur ?

Attendez que le terminal affiche que **tous les services sont démarrés**. Vous verrez des logs pour :

- `weather_postgres`
- `weather_redis`
- `weather_backend`
- `weather_celery_worker_1/2/3`
- `weather_nginx` ← **c'est ce service qui expose le port web**

Le port **n'apparaît pas pendant le build** (téléchargement des images, `npm install`, etc.). C'est normal.

### URLs

| URL | Description |
|-----|-------------|
| **http://localhost** | Dashboard principal (recommandé) |
| **http://localhost:8080** | Alternative si le port 80 est occupé |
| http://localhost/flower/ | Monitoring Celery (login : `admin` / `admin`) |
| http://localhost/api/weather/search/ | API REST |
| http://localhost:5173 | Frontend Vite seul (dev — proxy API intégré) |

### Utiliser l'interface (étape par étape)

1. Ouvrez **http://localhost** dans Chrome, Firefox ou Edge
2. Cliquez sur **Recherche** dans le menu
3. Saisissez une ville : `Kinshasa`, `Paris`, `London`…
4. Cliquez **Rechercher**
5. Observez la **progression des 7 tâches** :
   - En attente → En cours → Terminée
6. Une fois terminé, consultez :
   - Température, humidité, pression
   - Vent, qualité de l'air, indice UV
   - Prévisions 5 jours
   - Indice de confort + résumé météo
7. Menu **Historique** → voir les recherches passées

### Vérifier que les conteneurs tournent

**Windows (PowerShell) :**

```powershell
docker compose ps
```

**Linux :**

```bash
docker compose ps
# ou
podman-compose ps
```

Tous les services doivent être **Up** ou **running**.

---

## Architecture

```
React Frontend (Vite)
        ↓
   Nginx (:80 / :8080)
        ↓
Django REST API (Gunicorn)
        ↓
Redis (Message Broker)
        ↓
┌─────────────┬─────────────┬─────────────┐
│  Worker 1   │  Worker 2   │  Worker 3   │
└─────────────┴─────────────┴─────────────┘
        ↓
 OpenWeatherMap API
        ↓
   PostgreSQL (local ou Supabase)
```

### Conteneurs

| Service | Rôle |
|---------|------|
| `frontend` | Interface React |
| `backend` | API Django REST |
| `postgres` | Base de données locale (par défaut) |
| `redis` | Broker Celery |
| `nginx` | Reverse proxy (ports 80 et 8080) |
| `celery-worker-1/2/3` | Workers parallèles |
| `celery-beat` | Tâches planifiées |
| `flower` | Monitoring Celery |

---

## Parallélisation Celery

```
                    ┌─ Task 1 : Météo actuelle ────────┐
                    ├─ Task 2 : Prévisions 5 jours ────┤
POST /search/  →    ├─ Task 3 : Qualité de l'air ──────┤  GROUP (parallèle)
                    ├─ Task 4 : Informations vent ──────┤
                    └─ Task 5 : Indice UV ─────────────┘
                                    ↓
                              CHORD callback
                                    ↓
                         Task 6 : Indice de confort
                                    ↓
                         Task 7 : Résumé naturel
```

| # | Tâche | Exécution |
|---|-------|-----------|
| 1 | Météo actuelle | Parallèle |
| 2 | Prévisions 5 jours | Parallèle |
| 3 | Qualité de l'air | Parallèle |
| 4 | Informations vent | Parallèle |
| 5 | Indice UV | Parallèle |
| 6 | Indice de confort | Séquentiel |
| 7 | Résumé naturel | Séquentiel |

Les erreurs du pipeline sont gérées via `link_error` sur **chaque tâche individuelle** (contrainte Celery : on ne peut pas attacher un `link_error` directement à un `group` ou `chord`).

---

## Intégration Supabase

Le projet supporte **Supabase** en complément de la stack locale. Ce n'est pas un remplacement de l'API météo — c'est une option pour héberger la base PostgreSQL et utiliser le client Supabase côté frontend.

### Configuration frontend (React + Vite)

Créez `frontend/.env.local` :

```env
VITE_SUPABASE_URL=https://votre-projet.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=votre_cle_publishable
```

Le client est disponible dans `frontend/src/lib/supabase.js` :

```javascript
import { supabase, isSupabaseConfigured } from './lib/supabase';

if (isSupabaseConfigured()) {
  const { data } = await supabase.from('ma_table').select('*');
}
```

> Vite utilise le préfixe `VITE_` (et non `NEXT_PUBLIC_` comme dans Next.js).

### Configuration backend (Django → PostgreSQL Supabase)

Dans `.env` à la racine du projet :

```env
SUPABASE_URL=https://votre-projet.supabase.co
SUPABASE_PUBLISHABLE_KEY=votre_cle_publishable
SUPABASE_DB_PASSWORD=votre_mot_de_passe_db
```

Le mot de passe se trouve dans le dashboard Supabase : **Settings → Database → Connection string**.

Quand `SUPABASE_DB_PASSWORD` est renseigné, Django bascule automatiquement vers PostgreSQL Supabase (`db.<project-ref>.supabase.co`). Sinon, il utilise le conteneur PostgreSQL local.

Après bascule vers Supabase, appliquez les migrations :

```bash
docker compose exec backend python manage.py migrate
```

---

## Stack technique

| Couche | Technologies |
|--------|-------------|
| Backend | Python 3.12, Django 5, DRF, Celery |
| Frontend | React 18, Vite, Axios, Supabase JS |
| Infra | Docker / Podman, Nginx |
| Data | PostgreSQL 16 (local ou Supabase), Redis 7 |

---

## API REST

### `POST /api/weather/search/`

```json
{ "city": "Kinshasa" }
```

Réponse `202 Accepted` — le traitement est asynchrone via Celery.

### Autres endpoints

| Méthode | URL | Description |
|---------|-----|-------------|
| GET | `/api/weather/report/{id}/` | Rapport complet |
| GET | `/api/tasks/status/{id}/` | Progression des tâches |
| GET | `/api/weather/history/` | Historique |
| GET | `/api/weather/reports/` | Liste des rapports récents |

---

## Structure du projet

```
weather-analytics-dashboard/
├── backend/              # Django + Celery
│   └── apps/weather/
│       ├── api/          # Vues REST
│       ├── services/     # Couche météo (SOLID)
│       ├── tasks/        # Tâches Celery + orchestrateur
│       └── models/       # Modèles DB
├── frontend/             # React + Vite
│   ├── src/lib/supabase.js   # Client Supabase
│   └── .env.local            # Variables Vite (non versionné)
├── nginx/                # Config reverse proxy
├── docker-compose.yml
├── start.sh              # Lancement Linux
├── start.bat             # Lancement Windows
├── reset.sh              # Reset Podman / conteneurs
├── .env.example
└── README.md
```

---

## Variables d'environnement

Copiez `.env.example` vers `.env` :

```env
# Obligatoire
WEATHER_API_KEY=votre_cle_openweathermap

# Django
SECRET_KEY=change-me-to-a-secure-random-string
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,backend,nginx

# PostgreSQL local (par défaut)
POSTGRES_DB=weather_db
POSTGRES_USER=weather_user
POSTGRES_PASSWORD=weather_pass
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

# Redis / Celery
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/1

# Flower (monitoring)
FLOWER_USER=admin
FLOWER_PASSWORD=admin

# Supabase (optionnel)
SUPABASE_URL=https://votre-projet.supabase.co
SUPABASE_PUBLISHABLE_KEY=votre_cle_publishable
SUPABASE_DB_PASSWORD=
```

Pour le frontend, créez `frontend/.env.local` avec les variables `VITE_SUPABASE_*`.

> **Ne commitez jamais `.env` ni `frontend/.env.local`** — ils contiennent des secrets.

---

## Commandes utiles

### Arrêter le projet

```bash
# Ctrl+C dans le terminal, puis :
docker compose down
# ou
podman-compose down
```

### Voir les logs

```bash
docker compose logs -f backend
docker compose logs -f celery-worker-1
```

### Reconstruire après modification

```bash
docker compose up --build
```

### Tester l'API manuellement

```bash
curl -X POST http://localhost/api/weather/search/ \
  -H "Content-Type: application/json" \
  -d '{"city":"Kinshasa"}'
```

---

## Dépannage

### « Une erreur interne est survenue » lors d'une recherche

Consultez les logs backend :

```bash
docker compose logs -f backend
# ou
podman logs --tail 50 weather_backend
```

**Cause fréquente (corrigée) :** erreur Celery `Cannot add link to group: do that on individual tasks`. Le `link_error` doit être attaché à chaque tâche du pipeline, pas au chord entier. Vérifiez que `backend/apps/weather/tasks/orchestrator.py` est à jour.

**Autres causes possibles :**

- Workers Celery non démarrés → `docker compose ps`
- Clé API OpenWeatherMap invalide ou non activée
- Redis ou PostgreSQL indisponible

### Le port / dashboard n'apparaît pas

- Le **build est encore en cours** — attendez la fin (`npm install`, build backend, etc.)
- Vérifiez que `weather_nginx` est démarré : `docker compose ps` ou `podman-compose ps`
- Ouvrez **http://localhost** ou **http://localhost:8080** (pas seulement :5173)

### `localhost:5173` → ERR_CONNECTION_REFUSED

**Ne vous fiez pas au message Vite `Local: http://localhost:5173/`** — ce port est **à l'intérieur du conteneur**.

| URL correcte | Quand l'utiliser |
|--------------|------------------|
| **http://localhost** | Dashboard complet (recommandé) |
| **http://localhost:8080** | Si le port 80 est occupé |
| http://localhost:5173 | Frontend seul (proxy API vers backend) |

### Podman — conteneurs introuvables / `no such container`

Erreurs comme :

```
Error: "weather_postgres" is not a valid container
Error: short-name "nginx:alpine" did not resolve
```

**Cause :** Podman exige des noms d'images complets et un démarrage propre.

**Solution :**

```bash
cd ~/Public/Weather\ Analytics\ Dashboard
chmod +x reset.sh start.sh
./reset.sh
./start.sh
```

Vérifiez que tous les conteneurs tournent :

```bash
podman-compose ps
```

Vous devez voir **10 services Up** (postgres, redis, backend, 3 workers, beat, flower, frontend, nginx).

### Windows — Docker Desktop non démarré

Erreur : `error during connect` ou `Docker daemon not running`

→ Lancez **Docker Desktop** et attendez qu'il soit prêt (icône verte).

### Windows — WSL 2 requis

Docker Desktop peut demander WSL 2. Suivez : https://docs.microsoft.com/windows/wsl/install

### Linux — Podman + `distutils` / socket Docker

```bash
sudo apt install -y python3-setuptools podman-compose
podman-compose up --build
```

### Linux — `podman compose` échoue avec docker-compose v1

Utilisez **`podman-compose`** ou **`./start.sh`** (corrigé pour Podman).

### Erreur API météo / ville introuvable

- Vérifiez `WEATHER_API_KEY` dans `.env`
- Attendez l'activation de la clé (jusqu'à 2 h après inscription)
- Relancez : `docker compose down && docker compose up --build`

### Supabase — connexion base de données

- La clé `publishable` ne suffit pas pour Django — il faut `SUPABASE_DB_PASSWORD`
- Après changement de base, exécutez `python manage.py migrate`
- Vérifiez que le host Supabase est accessible depuis vos conteneurs (SSL requis)

### Chemin avec espaces (Linux)

```bash
cd "$HOME/Public/Weather Analytics Dashboard"
```

---

## Sécurité

- Clés API et secrets dans `.env` / `frontend/.env.local` uniquement
- CORS configuré
- Validation des entrées (DRF serializers)
- Gestion centralisée des exceptions
- Connexion Supabase PostgreSQL en SSL (`sslmode=require`)

---

## Auteur

Projet universitaire — **Weather Analytics Dashboard**

Démonstration de parallélisation Celery, message broker Redis, conteneurisation Docker, et intégration Supabase optionnelle.
