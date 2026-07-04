import { Link } from 'react-router-dom';
import './HomePage.css';

const FEATURES = [
  {
    icon: '⚡',
    title: 'Parallélisation Celery',
    desc: '7 tâches indépendantes exécutées simultanément par 3 workers Docker.',
  },
  {
    icon: '📨',
    title: 'Redis Message Broker',
    desc: 'File de messages Redis pour distribuer les tâches entre les workers.',
  },
  {
    icon: '🐳',
    title: 'Architecture Docker',
    desc: '9 conteneurs orchestrés : backend, frontend, workers, Redis, PostgreSQL, Nginx.',
  },
  {
    icon: '📊',
    title: 'Suivi en temps réel',
    desc: 'Progression des tâches via polling avec statuts En attente / En cours / Terminée.',
  },
];

const TASKS = [
  'Météo actuelle',
  'Prévisions 5 jours',
  'Qualité de l\'air',
  'Informations vent',
  'Indice UV',
  'Indice de confort',
  'Résumé naturel',
];

export default function HomePage() {
  return (
    <div className="home">
      <section className="hero">
        <h1 className="page-title">Weather Analytics Dashboard</h1>
        <p className="page-subtitle">
          Plateforme météo intelligente démontrant la parallélisation des tâches
          avec Celery, Redis et Docker.
        </p>
        <Link to="/search" className="btn btn-primary hero-cta">
          Rechercher une ville →
        </Link>
      </section>

      <section className="architecture-diagram card">
        <h2>Architecture</h2>
        <pre className="diagram">{`React Frontend
       ↓
Django REST API
       ↓
Redis (Message Broker)
       ↓
┌──────────┬──────────┬──────────┐
│ Worker 1 │ Worker 2 │ Worker 3 │
└──────────┴──────────┴──────────┘
       ↓
  API Météo (OpenWeatherMap)
       ↓
   PostgreSQL`}</pre>
      </section>

      <section className="grid grid-2 features">
        {FEATURES.map((f) => (
          <div key={f.title} className="card feature-card">
            <span className="feature-icon">{f.icon}</span>
            <h3>{f.title}</h3>
            <p>{f.desc}</p>
          </div>
        ))}
      </section>

      <section className="card tasks-section">
        <h2>Pipeline Celery (group + chord)</h2>
        <p className="tasks-desc">
          Les 5 premières tâches s'exécutent en parallèle via un <code>group</code>,
          puis un <code>chord</code> enchaîne le calcul du confort et la génération du résumé.
        </p>
        <ol className="task-pipeline">
          {TASKS.map((task, i) => (
            <li key={task} className={i < 5 ? 'parallel' : 'sequential'}>
              <span className="task-num">{i + 1}</span>
              {task}
              {i < 5 && <span className="parallel-badge">parallèle</span>}
            </li>
          ))}
        </ol>
      </section>
    </div>
  );
}
