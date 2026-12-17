import { lazy, Suspense, useState } from "react";
import { api } from "../lib/api.js";
import { LANGS, strings } from "../lib/i18n.js";
import { insideDistrict, nearestVillage, VILLAGES, villageName } from "../lib/places.js";

const MapPicker = lazy(() => import("./MapPicker.jsx"));

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

const ERROR_KEYS = {
  invalid_name: "errName",
  invalid_email: "errEmail",
  invalid_location: "errLocation",
};

export default function RegisterForm({ uiLang, onRegistered }) {
  const s = strings(uiLang);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [alertLang, setAlertLang] = useState(uiLang);
  const [villageId, setVillageId] = useState("");
  const [point, setPoint] = useState(null); // {lat, lon} from a map click
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);

  const near = point ? nearestVillage(point.lat, point.lon) : null;

  function clearError(key) {
    setErrors((e) => (e[key] || e.form ? { ...e, [key]: null, form: null } : e));
  }

  function pickVillage(id) {
    setVillageId(id);
    setPoint(null);
    setErrors((e) => ({ ...e, location: null }));
  }

  function pickPoint(p) {
    if (!insideDistrict(p.lat, p.lon)) {
      setErrors((e) => ({ ...e, location: s.errOutside }));
      return;
    }
    setPoint(p);
    setVillageId("");
    setErrors((e) => ({ ...e, location: null }));
  }

  function validate() {
    const e = {};
    if (!name.trim()) e.name = s.errName;
    if (!EMAIL_RE.test(email.trim())) e.email = s.errEmail;
    if (!villageId && !point) e.location = s.errLocation;
    return e;
  }

  async function submit(ev) {
    ev.preventDefault();
    const e = validate();
    setErrors(e);
    if (Object.values(e).some(Boolean)) {
      // Bring the first problem into view (the form is long on a phone).
      requestAnimationFrame(() =>
        ev.target.querySelector(".error")?.closest(".field")?.scrollIntoView({
          behavior: "smooth",
          block: "center",
        }),
      );
      return;
    }

    const body = { name: name.trim(), email: email.trim(), lang: alertLang };
    if (villageId) {
      const v = VILLAGES.find((x) => x.id === villageId);
      Object.assign(body, { village_id: v.id, lat: v.lat, lon: v.lon, place_name: v.name_en });
    } else {
      Object.assign(body, {
        village_id: null,
        lat: Math.round(point.lat * 10000) / 10000,
        lon: Math.round(point.lon * 10000) / 10000,
        place_name: `Near ${near.village.name_en}`,
      });
    }

    setSubmitting(true);
    try {
      const { farmer } = await api.register(body);
      onRegistered(farmer);
    } catch (err) {
      const key = ERROR_KEYS[err.code];
      setErrors({ form: key ? s[key] : s.errGeneric });
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form className="card form" onSubmit={submit} noValidate>
      <h2>{s.registerTitle}</h2>

      <label className="field">
        <span>{s.name}</span>
        <input
          value={name}
          onChange={(e) => {
            setName(e.target.value);
            clearError("name");
          }}
          autoComplete="name"
          aria-invalid={!!errors.name}
        />
        {errors.name && <small className="error">{errors.name}</small>}
      </label>

      <label className="field">
        <span>{s.village}</span>
        <select
          value={villageId}
          onChange={(e) => (e.target.value ? pickVillage(e.target.value) : setVillageId(""))}
          aria-invalid={!!errors.location}
        >
          <option value="">{s.chooseVillage}</option>
          {VILLAGES.map((v) => (
            <option key={v.id} value={v.id}>
              {villageName(v, uiLang)}
              {v.taluka_en !== v.name_en &&
                (uiLang === "en" ? ` (${v.taluka_en})` : ` (${v.taluka_mr})`)}
            </option>
          ))}
        </select>
      </label>

      <div className="field">
        <span>{s.orMap}</span>
        <small className="hint">{s.mapHint}</small>
        <Suspense fallback={<div className="map-wrap map-loading">{s.loading}</div>}>
          <MapPicker
            lang={uiLang}
            selectedVillageId={villageId}
            point={point}
            onPickVillage={pickVillage}
            onPickPoint={pickPoint}
          />
        </Suspense>
        {near && (
          <small className="picked">
            {s.pickedNear(villageName(near.village, uiLang), Math.max(1, Math.round(near.km)))}
          </small>
        )}
        {errors.location && <small className="error">{errors.location}</small>}
      </div>

      <label className="field">
        <span>{s.email}</span>
        <input
          type="email"
          inputMode="email"
          value={email}
          onChange={(e) => {
            setEmail(e.target.value);
            clearError("email");
          }}
          autoComplete="email"
          aria-invalid={!!errors.email}
        />
        <small className="hint">{s.emailHint}</small>
        {errors.email && <small className="error">{errors.email}</small>}
      </label>

      <fieldset className="field">
        <legend>{s.language}</legend>
        <div className="segmented">
          {LANGS.map((l) => (
            <label key={l.code} className={alertLang === l.code ? "active" : ""}>
              <input
                type="radio"
                name="alert-lang"
                value={l.code}
                checked={alertLang === l.code}
                onChange={() => setAlertLang(l.code)}
              />
              {l.label}
            </label>
          ))}
        </div>
      </fieldset>

      {errors.form && <p className="error">{errors.form}</p>}

      <button className="primary" type="submit" disabled={submitting}>
        {submitting ? s.submitting : s.submit}
      </button>
    </form>
  );
}
