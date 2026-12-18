import { useCallback, useEffect, useState } from "react";
import { api } from "../lib/api.js";
import { strings } from "../lib/i18n.js";
import { placeLabel } from "../lib/places.js";
import AlertCard from "./AlertCard.jsx";
import RiskTimeline from "./RiskTimeline.jsx";

export default function Dashboard({ farmerId, uiLang, onSwitchFarmer }) {
  const s = strings(uiLang);
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [simulating, setSimulating] = useState(false);
  const [simError, setSimError] = useState(null);
  const [freshAlertId, setFreshAlertId] = useState(null);
  const [simDone, setSimDone] = useState(null);

  const load = useCallback(async () => {
    try {
      setData(await api.getFarmer(farmerId));
      setError(null);
    } catch (err) {
      setError(err.code === "not_found" ? s.errNotFound : s.errGeneric);
    }
  }, [farmerId, s.errNotFound, s.errGeneric]);

  useEffect(() => {
    load();
  }, [load]);

  async function simulate() {
    setSimulating(true);
    setSimError(null);
    setSimDone(null);
    try {
      const { alert } = await api.simulate(farmerId);
      setFreshAlertId(alert.id);
      setSimDone({ emailed: alert.emailed });
      setData((d) => ({ ...d, alerts: [alert, ...d.alerts] }));
      // Bring the new alert into view once it has rendered.
      requestAnimationFrame(() =>
        document.getElementById(`alert-${alert.id}`)?.scrollIntoView({ behavior: "smooth", block: "start" }),
      );
    } catch {
      setSimError(s.errGeneric);
    } finally {
      setSimulating(false);
    }
  }

  if (error) {
    return (
      <section className="card">
        <p className="error">{error}</p>
        <button className="secondary" onClick={onSwitchFarmer}>{s.switchFarmer}</button>
      </section>
    );
  }
  if (!data) return <p className="muted center">{s.loading}</p>;

  const { farmer, thresholds, nights, alerts } = data;
  const place = placeLabel(farmer, uiLang);

  return (
    <>
      <section className="welcome">
        <h2>{s.hello(farmer.name)}</h2>
        <p className="muted">📍 {place}</p>
      </section>

      <RiskTimeline nights={nights} thresholds={thresholds} lang={uiLang} />

      <section className="card simulate">
        <button className="primary" onClick={simulate} disabled={simulating}>
          {simulating ? s.simulating : `❄ ${s.simulate}`}
        </button>
        <small className="muted">{s.simulateHint}</small>
        {simDone && <p className="success" role="status">✓ {s.simDone(simDone.emailed)}</p>}
        {simError && <p className="error">{simError}</p>}
      </section>

      <section className="card">
        <h2>{s.alerts}</h2>
        {alerts.length === 0 ? (
          <p className="muted">{s.noAlerts}</p>
        ) : (
          <div className="alerts">
            {alerts.map((a) => (
              <div key={a.id} id={`alert-${a.id}`} className={a.id === freshAlertId ? "fresh" : undefined}>
                <AlertCard alert={a} uiLang={uiLang} />
              </div>
            ))}
          </div>
        )}
      </section>

      <p className="center">
        <button className="link" onClick={onSwitchFarmer}>{s.switchFarmer}</button>
      </p>
    </>
  );
}
