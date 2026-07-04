import './TaskProgress.css';

const STATUS_LABELS = {
  pending: 'En attente',
  running: 'En cours',
  completed: 'Terminée',
  failed: 'Échouée',
  retry: 'Nouvelle tentative',
};

const STATUS_CLASS = {
  pending: 'badge-pending',
  running: 'badge-running',
  completed: 'badge-completed',
  failed: 'badge-failed',
  retry: 'badge-running',
};

export default function TaskProgress({ progress, tasks }) {
  if (!progress) return null;

  return (
    <div className="task-progress card">
      <div className="task-progress-header">
        <h3>Progression des tâches Celery</h3>
        <span className="progress-percent">{progress.percentage}%</span>
      </div>

      <div className="progress-bar">
        <div
          className="progress-bar-fill"
          style={{ width: `${progress.percentage}%` }}
        />
      </div>

      <div className="progress-stats">
        <span>{progress.completed}/{progress.total} terminées</span>
        {progress.running > 0 && (
          <span className="running-indicator">{progress.running} en cours</span>
        )}
      </div>

      {tasks && (
        <ul className="task-list">
          {tasks.map((task) => (
            <li key={task.id} className={`task-item task-${task.status}`}>
              <div className="task-info">
                <span className="task-name">{task.task_type_display}</span>
                {task.worker_name && (
                  <span className="task-worker">{task.worker_name}</span>
                )}
              </div>
              <span className={`badge ${STATUS_CLASS[task.status]}`}>
                {STATUS_LABELS[task.status] || task.status_display}
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
