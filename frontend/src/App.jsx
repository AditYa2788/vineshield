import { useEffect, useState } from "react";
import Dashboard from "./components/Dashboard.jsx";
import HowItWorks from "./components/HowItWorks.jsx";
import RegisterForm from "./components/RegisterForm.jsx";
import { backendInfo, USING_MOCK } from "./lib/api.js";
import { LANGS, strings } from "./lib/i18n.js";

const LANG_KEY = "vineshield.uiLang";
const FARMER_KEY = "vineshield.farmerId";

// Routes: "#/" registration, "#/f/<id>" a farmer's dashboard.
function farmerIdFromHash() {
  const m = window.location.hash.match(/^#\/f\/([\w-]+)$/);
  return m ? m[1] : null;
}

export default function App() {
  const [uiLang, setUiLang] = useState(() => localStorage.getItem(LANG_KEY) || "mr");
  const [farmerId, setFarmerId] = useState(farmerIdFromHash);
  const [savedId] = useState(() => localStorage.getItem(FARMER_KEY));
  const [info, setInfo] = useState(null);
  const s = strings(uiLang);

  useEffect(() => {
    const onHash = () => setFarmerId(farmerIdFromHash());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  useEffect(() => {
    localStorage.setItem(LANG_KEY, uiLang);
    document.documentElement.lang = uiLang;
  }, [uiLang]);

  useEffect(() => {
    backendInfo().then(setInfo);
  }, []);

  function openDashboard(id) {
    localStorage.setItem(FARMER_KEY, id);
    window.location.hash = `#/f/${id}`;
  }

  function switchFarmer() {
    localStorage.removeItem(FARMER_KEY);
    window.location.hash = "#/";
  }

  return (
    <div className="app">
      <header className="topbar">
        <a href="#/" className="brand">
          <span className="logo" aria-hidden="true">🍇</span>
          <span>
            <strong>VineShield</strong>
            <small>{s.tagline}</small>
          </span>
        </a>
        <nav className="lang-switch" aria-label="Language">
          {LANGS.map((l) => (
            <button
              key={l.code}
              className={uiLang === l.code ? "active" : ""}
              onClick={() => setUiLang(l.code)}
              aria-pressed={uiLang === l.code}
            >
              {l.label}
            </button>
          ))}
        </nav>
      </header>

      {USING_MOCK && <div className="banner">{s.mockBanner}</div>}

      <main className="page">
        {farmerId ? (
          <Dashboard
            key={farmerId}
            farmerId={farmerId}
            uiLang={uiLang}
            onSwitchFarmer={switchFarmer}
          />
        ) : (
          <>
            <p className="intro">{s.intro}</p>
            {savedId && (
              <p className="center">
                <button className="secondary" onClick={() => openDashboard(savedId)}>
                  {s.openDashboard}
                </button>
              </p>
            )}
            <RegisterForm uiLang={uiLang} onRegistered={(f) => openDashboard(f.id)} />
            <HowItWorks uiLang={uiLang} />
          </>
        )}
      </main>

      <footer className="footer muted">
        {info ? s.poweredBy(info.region) : "VineShield"} · Forecast: Open-Meteo · Map: OpenStreetMap
      </footer>
    </div>
  );
}
