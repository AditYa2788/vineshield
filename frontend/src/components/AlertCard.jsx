import { formatDateTime, formatTemp, strings } from "../lib/i18n.js";
import { LevelBadge, nightLabel } from "./RiskTimeline.jsx";

// The alert's own text is in the farmer's alert language; labels follow the UI language.
export default function AlertCard({ alert, uiLang }) {
  const s = strings(uiLang);
  return (
    <article className={`alert level-${alert.level}`}>
      <header>
        <LevelBadge level={alert.level} lang={uiLang} />
        <span className="alert-temp">
          {nightLabel(alert.night_of, uiLang)} · {formatTemp(alert.min_temp_c, uiLang)}°C
        </span>
        {alert.simulated && <span className="tag">{s.demoTag}</span>}
        {alert.emailed && <span className="tag">✉ {s.emailedTag}</span>}
        {alert.written_by === "bedrock" && <span className="tag">{s.aiTag}</span>}
      </header>

      <p className="alert-message" lang={alert.lang}>
        {alert.message}
      </p>

      <h3>{s.whatToDo}</h3>
      <ol className="actions" lang={alert.lang}>
        {alert.actions.map((a) => (
          <li key={a.id}>{a.text}</li>
        ))}
      </ol>

      <div className="voice">
        <span>{s.voiceNote}</span>
        {alert.audio_url ? (
          <audio controls preload="none" src={alert.audio_url} />
        ) : (
          <small className="muted">{s.noAudio}</small>
        )}
      </div>

      <footer className="muted">{formatDateTime(alert.created_at, uiLang)}</footer>
    </article>
  );
}
