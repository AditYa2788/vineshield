import { formatDate, formatTemp, formatTime, strings } from "../lib/i18n.js";
import { addDays, istDateString } from "../lib/risk.js";

export function nightLabel(nightOf, lang) {
  const s = strings(lang);
  const today = istDateString();
  if (nightOf === today) return s.tonight;
  if (nightOf === addDays(today, 1)) return s.tomorrowNight;
  return formatDate(nightOf, lang);
}

export function LevelBadge({ level, lang }) {
  const s = strings(lang);
  return <span className={`badge level-${level || "ok"}`}>{s.levels[level || "ok"]}</span>;
}

export default function RiskTimeline({ nights, thresholds, lang }) {
  const s = strings(lang);
  return (
    <section className="card">
      <h2>{s.upcoming}</h2>
      {nights.length === 0 ? (
        <p className="muted">{s.noForecast}</p>
      ) : (
        <ol className="timeline">
          {nights.map((n) => (
            <li key={n.night_of} className={`night level-${n.level || "ok"}`}>
              <div className="night-head">
                <strong>{nightLabel(n.night_of, lang)}</strong>
                <span className="muted">{formatDate(n.night_of, lang)}</span>
              </div>
              <small className="muted temp-label">{s.forecastLow}</small>
              <div className="night-temp">
                {formatTemp(n.min_temp_c, lang)}
                <span>°C</span>
              </div>
              <LevelBadge level={n.level} lang={lang} />
              <small className="muted">{s.coldestAt(formatTime(n.coldest_at, lang))}</small>
            </li>
          ))}
        </ol>
      )}
      <p className="note">
        {s.thresholdNote({
          watch_c: formatTemp(thresholds.watch_c, lang),
          warning_c: formatTemp(thresholds.warning_c, lang),
          severe_c: formatTemp(thresholds.severe_c, lang),
        })}
      </p>
    </section>
  );
}
