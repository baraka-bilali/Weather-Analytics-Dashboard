import { Link, useLocation } from 'react-router-dom';
import './Layout.css';

const NAV_ITEMS = [
  { path: '/', label: 'Accueil' },
  { path: '/search', label: 'Recherche' },
  { path: '/history', label: 'Historique' },
];

export default function Layout({ children }) {
  const location = useLocation();

  return (
    <div className="layout">
      <header className="header">
        <div className="container header-inner">
          <Link to="/" className="logo">
            <span className="logo-icon">⛅</span>
            <span className="logo-text">Weather Analytics</span>
          </Link>
          <nav className="nav">
            {NAV_ITEMS.map(({ path, label }) => (
              <Link
                key={path}
                to={path}
                className={`nav-link ${location.pathname === path ? 'active' : ''}`}
              >
                {label}
              </Link>
            ))}
          </nav>
        </div>
      </header>
      <main className="main">
        <div className="container">{children}</div>
      </main>
      <footer className="footer">
        <div className="container">
          <p>Celery + Redis + Docker — Parallélisation des tâches météo</p>
          <a href="/flower/" target="_blank" rel="noopener noreferrer">Flower Monitoring</a>
        </div>
      </footer>
    </div>
  );
}
