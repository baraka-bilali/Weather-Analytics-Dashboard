import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getReport, getTaskStatus } from '../api/weatherApi';
import TaskProgress from '../components/TaskProgress';
import WeatherCard from '../components/WeatherCard';

export default function ReportPage() {
  const { id } = useParams();
  const [report, setReport] = useState(null);
  const [taskData, setTaskData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [reportRes, taskRes] = await Promise.all([
          getReport(id),
          getTaskStatus(id),
        ]);
        setReport(reportRes.data.data);
        setTaskData(taskRes.data.data);
      } catch {
        setError('Rapport introuvable.');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  if (loading) return <p className="loading-text">Chargement du rapport...</p>;
  if (error) return <div className="error-message">{error}</div>;

  return (
    <div>
      <Link to="/history" className="back-link">← Retour à l'historique</Link>
      <h1 className="page-title">
        Rapport météo #{report.id}
      </h1>
      <p className="page-subtitle">
        {report.city?.name} — {report.status_display}
      </p>

      {taskData && (
        <TaskProgress progress={taskData.progress} tasks={taskData.tasks} />
      )}

      <WeatherCard report={report} />
    </div>
  );
}
