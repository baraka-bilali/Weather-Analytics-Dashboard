import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getHistory } from '../api/weatherApi';
import './HistoryPage.css';

export default function HistoryPage() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    getHistory()
      .then(({ data }) => setHistory(data.data))
      .catch(() => setError('Impossible de charger l\'historique.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p className="loading-text">Chargement...</p>;
  if (error) return <div className="error-message">{error}</div>;

  return (
    <div className="history-page">
      <h1 className="page-title">Historique des recherches</h1>
      <p className="page-subtitle">Toutes les recherches météo enregistrées en base PostgreSQL.</p>

      {history.length === 0 ? (
        <div className="card empty-state">
          <p>Aucune recherche effectuée.</p>
          <Link to="/search" className="btn btn-primary">Lancer une recherche</Link>
        </div>
      ) : (
        <div className="history-list">
          {history.map((item) => (
            <div key={item.id} className="card history-item">
              <div className="history-info">
                <h3>{item.city_name}</h3>
                <span className="history-date">
                  {new Date(item.created_at).toLocaleString('fr-FR')}
                </span>
              </div>
              {item.report && (
                <div className="history-report">
                  <span className={`badge badge-${item.report.status}`}>
                    {item.report.status_display}
                  </span>
                  {item.report.temperature != null && (
                    <span className="history-temp">{Math.round(item.report.temperature)}°C</span>
                  )}
                  <Link to={`/report/${item.report.id}`} className="btn btn-secondary">
                    Détails
                  </Link>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
