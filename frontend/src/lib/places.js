import villagesData from "@data/villages.json";
import { strings } from "./i18n.js";

export const VILLAGES = villagesData.villages;

// Roughly Nashik district: inside this box AND within MAX_KM of a listed village.
// The box alone lets in parts of neighbouring districts (e.g. Akole, Ahmednagar).
export const DISTRICT_BOUNDS = { minLat: 19.3, maxLat: 21.1, minLon: 73.3, maxLon: 74.9 };
export const MAX_KM_FROM_VILLAGE = 30;
export const MAP_CENTER = [20.15, 74.0];

export function insideDistrict(lat, lon) {
  const b = DISTRICT_BOUNDS;
  const inBox = lat >= b.minLat && lat <= b.maxLat && lon >= b.minLon && lon <= b.maxLon;
  return inBox && nearestVillage(lat, lon).km <= MAX_KM_FROM_VILLAGE;
}

function distanceKm(lat1, lon1, lat2, lon2) {
  const rad = Math.PI / 180;
  const dLat = (lat2 - lat1) * rad;
  const dLon = (lon2 - lon1) * rad;
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(lat1 * rad) * Math.cos(lat2 * rad) * Math.sin(dLon / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.sqrt(a));
}

export function nearestVillage(lat, lon) {
  let best = null;
  for (const v of VILLAGES) {
    const d = distanceKm(lat, lon, v.lat, v.lon);
    if (!best || d < best.km) best = { village: v, km: d };
  }
  return best;
}

export function villageName(v, lang) {
  return lang === "en" ? v.name_en : v.name_mr; // Hindi readers read the Devanagari name too
}

// A farmer's place in `lang`: the village, or "near <village>" for a map pin.
export function placeLabel(farmer, lang) {
  const village = VILLAGES.find((v) => v.id === farmer.village_id);
  if (village) return villageName(village, lang);
  const near = nearestVillage(farmer.lat, farmer.lon);
  return strings(lang).near(villageName(near.village, lang));
}
