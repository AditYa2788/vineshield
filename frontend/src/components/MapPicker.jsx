import { CircleMarker, MapContainer, TileLayer, Tooltip, useMapEvents } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import { MAP_CENTER, VILLAGES, villageName } from "../lib/places.js";

function ClickHandler({ onPick }) {
  useMapEvents({
    click(e) {
      onPick({ lat: e.latlng.lat, lon: e.latlng.lng });
    },
  });
  return null;
}

// Villages are clickable dots; a click anywhere else drops a custom pin.
export default function MapPicker({ lang, selectedVillageId, point, onPickVillage, onPickPoint }) {
  return (
    <div className="map-wrap">
      <MapContainer center={MAP_CENTER} zoom={8} scrollWheelZoom={false} className="map">
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <ClickHandler onPick={onPickPoint} />
        {VILLAGES.map((v) => {
          const selected = v.id === selectedVillageId;
          return (
            <CircleMarker
              key={v.id}
              center={[v.lat, v.lon]}
              radius={selected ? 10 : 6}
              pathOptions={{
                color: "#ffffff",
                weight: 2,
                fillColor: selected ? "#5b2a86" : "#8a63ad",
                fillOpacity: 1,
              }}
              eventHandlers={{
                click: (e) => {
                  e.originalEvent?.stopPropagation();
                  onPickVillage(v.id);
                },
              }}
            >
              <Tooltip direction="top" offset={[0, -6]}>
                {villageName(v, lang)}
              </Tooltip>
            </CircleMarker>
          );
        })}
        {point && (
          <CircleMarker
            center={[point.lat, point.lon]}
            radius={11}
            pathOptions={{ color: "#ffffff", weight: 3, fillColor: "#1f7a5a", fillOpacity: 1 }}
          />
        )}
      </MapContainer>
    </div>
  );
}
