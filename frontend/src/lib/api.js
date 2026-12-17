// Talks to the AWS backend (docs/api.md). Farmer data falls back to an in-browser
// mock that follows the same contract when VITE_API_URL is unset, or when
// VITE_USE_MOCK=true (the API is deployed but its /farmers routes are not yet).
// The /hello health check always uses the real API when VITE_API_URL is set.

import adviceData from "@data/advice.json";
import { strings } from "./i18n.js";
import { insideDistrict, nearestVillage, placeLabel, VILLAGES } from "./places.js";
import {
  addDays, DEFAULT_THRESHOLDS, evaluateNights, fetchHourly, istDateString, levelRank,
} from "./risk.js";

const API_URL = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");
export const USING_MOCK = !API_URL || import.meta.env.VITE_USE_MOCK === "true";

export class ApiError extends Error {
  constructor(code, message, status) {
    super(message || code);
    this.code = code;
    this.status = status;
  }
}

async function request(method, path, body) {
  let resp;
  try {
    resp = await fetch(`${API_URL}${path}`, {
      method,
      headers: body ? { "content-type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError("network", "Network error");
  }
  const json = await resp.json().catch(() => ({}));
  if (!resp.ok) throw new ApiError(json.error || "server", json.message, resp.status);
  return json;
}

// ---------- mock backend ----------

const STORE_KEY = "vineshield.mock.v1";
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function load() {
  try {
    return JSON.parse(localStorage.getItem(STORE_KEY)) || {};
  } catch {
    return {};
  }
}

function save(store) {
  localStorage.setItem(STORE_KEY, JSON.stringify(store));
}

function nowIst() {
  return new Date(Date.now() + 5.5 * 3600 * 1000).toISOString().slice(0, 19);
}

function newId() {
  return crypto.randomUUID ? crypto.randomUUID() : String(Date.now());
}

// Same rule as backend/src/shared/advice.py default_pick().
function defaultActions(level, lang) {
  return adviceData.actions
    .filter((a) => a.vetted === true && levelRank(a.min_level) <= levelRank(level))
    .sort(
      (a, b) =>
        a.priority - b.priority ||
        levelRank(b.min_level) - levelRank(a.min_level) ||
        a.id.localeCompare(b.id),
    )
    .slice(0, 4)
    .map((a) => ({ id: a.id, text: a[lang] || a.en }));
}

const mock = {
  async register(input) {
    const name = (input.name || "").trim();
    const email = (input.email || "").trim();
    if (!name) throw new ApiError("invalid_name");
    if (!EMAIL_RE.test(email)) throw new ApiError("invalid_email");
    if (!["mr", "hi", "en"].includes(input.lang)) throw new ApiError("invalid_lang");

    let { lat, lon, place_name: placeName } = input;
    const village = VILLAGES.find((v) => v.id === input.village_id);
    if (village) {
      ({ lat, lon } = village);
      placeName = placeName || village.name_en;
    } else if (lat == null || lon == null || !insideDistrict(lat, lon)) {
      throw new ApiError("invalid_location");
    }
    const farmer = {
      id: newId(),
      name,
      email,
      lang: input.lang,
      village_id: village ? village.id : null,
      place_name: placeName || nearestVillage(lat, lon).village.name_en,
      lat,
      lon,
      created_at: nowIst(),
    };
    const store = load();
    store[farmer.id] = { farmer, alerts: [] };
    save(store);
    return { farmer };
  },

  async getFarmer(id) {
    const entry = load()[id];
    if (!entry) throw new ApiError("not_found", null, 404);
    let nights = [];
    try {
      const { times, temps } = await fetchHourly(entry.farmer.lat, entry.farmer.lon);
      nights = evaluateNights(times, temps, istDateString(), DEFAULT_THRESHOLDS);
    } catch {
      nights = []; // forecast down: the dashboard says so
    }
    return {
      farmer: entry.farmer,
      thresholds: DEFAULT_THRESHOLDS,
      nights,
      alerts: [...entry.alerts].reverse(),
    };
  },

  async simulate(id) {
    const store = load();
    const entry = store[id];
    if (!entry) throw new ApiError("not_found", null, 404);
    await new Promise((r) => setTimeout(r, 1200)); // feel like a real pipeline run

    const { farmer } = entry;
    const lang = farmer.lang;
    const s = strings(lang);
    const tonight = istDateString();
    const level = "severe";
    const temp = 3;
    const place = placeLabel(farmer, lang);
    const alert = {
      id: newId(),
      created_at: nowIst(),
      night_of: tonight,
      level,
      min_temp_c: temp,
      coldest_at: `${addDays(tonight, 1)}T06:00`,
      lang,
      message: s.alertMessage({ place, night: s.tonight, temp, level: s.levels[level] }),
      actions: defaultActions(level, lang),
      audio_url: null,
      emailed: false,
      simulated: true,
    };
    entry.alerts.push(alert);
    save(store);
    return { alert };
  },
};

// ---------- public API ----------

export const api = USING_MOCK
  ? mock
  : {
      register: (input) => request("POST", "/farmers", input),
      getFarmer: (id) => request("GET", `/farmers/${encodeURIComponent(id)}`),
      simulate: (id) => request("POST", `/farmers/${encodeURIComponent(id)}/simulate`),
    };

export async function backendInfo() {
  if (!API_URL) return null;
  try {
    return await request("GET", "/hello");
  } catch {
    return null;
  }
}
