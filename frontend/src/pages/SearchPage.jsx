import { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { searchWeather, getTaskStatus, getReport } from '../api/weatherApi';
import TaskProgress from '../components/TaskProgress';
import WeatherCard from '../components/WeatherCard';
import './SearchPage.css';

const POLL_INTERVAL = 1500;

export default function SearchPage() {
  const [city, setCity] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [reportId, setReportId] = useState(null);
  const [taskData, setTaskData] = useState(null);
  const [report, setReport] = useState(null);
  const pollRef = useRef(null);
  const navigate = useNavigate();

  const stopPolling = useCallback(() => {
    if (pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
  }, []);

  const pollStatus = useCallback(async (id) => {
    try {
      const { data } = await getTaskStatus(id);
      setTaskData(data.data);

      if (data.data.progress.is_complete) {
        stopPolling();
        const reportRes = await getReport(id);
        setReport(reportRes.data.data);
        setLoading(false);
      } else if (data.data.report_status === 'failed') {
        stopPolling();
        setError('Le pipeline météo a échoué. Vérifiez la clé API et les logs Celery.');
        setLoading(false);
      }
    } catch {
      stopPolling();
      setError('Erreur lors du suivi des tâches.');
      setLoading(false);
    }
  }, [stopPolling]);

  useEffect(() => () => stopPolling(), [stopPolling]);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!city.trim()) return;

    setLoading(true);
    setError(null);
    setReport(null);
    setTaskData(null);
    setReportId(null);
    stopPolling();

    try {
      const { data } = await searchWeather(city.trim());
      const id = data.data.report_id;
      setReportId(id);
      pollRef.current = setInterval(() => pollStatus(id), POLL_INTERVAL);
      pollStatus(id);
    } catch (err) {
      const msg = err.response?.data?.error?.message || 'Erreur lors de la recherche.';
      setError(msg);
      setLoading(false);
    }
  };

  return (
    <div className="search-page">
      <h1 className="page-title">Recherche météo</h1>
      <p className="page-subtitle">
        Saisissez une ville — le traitement est délégué à Celery (aucun appel API synchrone).
      </p>

      <form onSubmit={handleSearch} className="input-group search-form">
        <input
          type="text"
          value={city}
          onChange={(e) => setCity(e.target.value)}
          placeholder="Ex: Kinshasa, Paris, Tokyo..."
          disabled={loading}
        />
        <button type="submit" className="btn btn-primary" disabled={loading || !city.trim()}>
          {loading ? 'Analyse en cours...' : 'Rechercher'}
        </button>
      </form>

      {error && <div className="error-message">{error}</div>}

      {loading && taskData && (
        <TaskProgress progress={taskData.progress} tasks={taskData.tasks} />
      )}

      {report && (
        <div className="results-section">
          <div className="results-header">
            <h2>Résultats</h2>
            <button
              className="btn btn-secondary"
              onClick={() => navigate(`/report/${reportId}`)}
            >
              Voir le rapport complet
            </button>
          </div>
          <WeatherCard report={report} />
        </div>
      )}

      {!loading && !report && (
        <div className="search-hints card">
          <h3>Villes suggérées</h3>
          <div className="hint-cities">
            {['Kinshasa', 'Paris', 'London', 'New York', 'Tokyo'].map((c) => (
              <button
                key={c}
                type="button"
                className="hint-city"
                onClick={() => setCity(c)}
              >
                {c}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
