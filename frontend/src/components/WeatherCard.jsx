import './WeatherCard.css';

function WeatherIcon({ icon, size = 'md' }) {
  if (!icon) return <span className={`weather-emoji ${size}`}>🌤️</span>;
  return (
    <img
      src={`https://openweathermap.org/img/wn/${icon}@2x.png`}
      alt="Météo"
      className={`weather-icon ${size}`}
    />
  );
}

export default function WeatherCard({ report }) {
  if (!report) return null;

  const { city, air_quality: airQuality } = report;

  return (
    <div className="weather-results">
      <div className="card weather-main">
        <div className="weather-main-header">
          <div>
            <h2>{city?.name}{city?.country ? `, ${city.country}` : ''}</h2>
            <p className="weather-desc">{report.description}</p>
          </div>
          <WeatherIcon icon={report.icon} size="lg" />
        </div>
        <div className="weather-temp">
          {report.temperature != null ? `${Math.round(report.temperature)}°C` : '—'}
        </div>
        {report.feels_like != null && (
          <p className="feels-like">Ressenti {Math.round(report.feels_like)}°C</p>
        )}
      </div>

      <div className="grid grid-4">
        <StatCard label="Humidité" value={report.humidity != null ? `${report.humidity}%` : '—'} />
        <StatCard label="Pression" value={report.pressure != null ? `${report.pressure} hPa` : '—'} />
        <StatCard
          label="Vent"
          value={report.wind_speed != null ? `${report.wind_speed} m/s` : '—'}
          sub={report.wind_direction != null ? `${report.wind_direction}°` : ''}
        />
        <StatCard label="Indice UV" value={report.uv_index != null ? report.uv_index.toFixed(1) : '—'} />
      </div>

      {airQuality && (
        <div className="card air-quality">
          <h3>Qualité de l'air</h3>
          <div className="grid grid-4">
            <StatCard label="AQI" value={`${airQuality.aqi}/5`} />
            <StatCard label="Niveau" value={airQuality.aqi_level_display || airQuality.aqi_level} />
            <StatCard label="PM2.5" value={airQuality.pm2_5?.toFixed(1) ?? '—'} />
            <StatCard label="PM10" value={airQuality.pm10?.toFixed(1) ?? '—'} />
          </div>
        </div>
      )}

      {report.comfort_index != null && (
        <div className="card comfort-card">
          <h3>Indice de confort</h3>
          <div className="comfort-display">
            <span className="comfort-score">{report.comfort_index}</span>
            <span className="comfort-label">{report.comfort_label}</span>
          </div>
        </div>
      )}

      {report.forecasts?.length > 0 && (
        <div className="card">
          <h3>Prévisions 5 jours</h3>
          <div className="forecast-grid">
            {report.forecasts.map((f) => (
              <div key={f.date} className="forecast-item">
                <WeatherIcon icon={f.icon} size="sm" />
                <span className="forecast-date">{f.date}</span>
                <span className="forecast-temp">{Math.round(f.temp_min)}° / {Math.round(f.temp_max)}°</span>
                <span className="forecast-desc">{f.description}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {report.summary && (
        <div className="card summary-card">
          <h3>Résumé météo</h3>
          <p>{report.summary}</p>
        </div>
      )}
    </div>
  );
}

function StatCard({ label, value, sub }) {
  return (
    <div className="card stat-card">
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
      {sub && <div className="stat-sub">{sub}</div>}
    </div>
  );
}
