import { useEffect, useRef, useState } from "react";
import { GeoJSONSource, LngLatBounds, Map as MapLibreMap, Marker, Popup, setWorkerUrl } from "maplibre-gl";
import workerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url";
import "maplibre-gl/dist/maplibre-gl.css";
import type { Trip } from "./types";
import { boltIcon, forkIcon } from "./icons";

setWorkerUrl(workerUrl);

function lineFrom(coordinates: [number, number][]) {
  return {
    type: "Feature" as const,
    properties: {},
    geometry: { type: "LineString" as const, coordinates },
  };
}

/** A round or square badge for the map, with an optional icon and a popup */
function makePin(kind: string, label: string, point: [number, number], icon = "") {
  const badge = document.createElement("div");
  badge.className = `pin pin-${kind}`;
  badge.innerHTML = icon;
  const pin = new Marker({ element: badge })
    .setLngLat(point)
    .setPopup(new Popup({ offset: 20 }).setText(label));
  badge.setAttribute("aria-label", label);
  return pin;
}

export default function TripMap({ trip }: { trip: Trip | null }) {
  const container = useRef<HTMLDivElement>(null);
  const [map, setMap] = useState<MapLibreMap | null>(null);
  const [failed, setFailed] = useState(false);

  // 1. Create the map once, with an empty route line
  useEffect(() => {
    if (!container.current) return;

    let newMap: MapLibreMap;
    try {
      newMap = new MapLibreMap({
        container: container.current,
        style: "https://tiles.openfreemap.org/styles/liberty",
        center: [-120.5, 36],
        zoom: 5.5,
      });
    } catch {
      setFailed(true); // no WebGL: keep the rest of the page working
      return;
    }

    newMap.on("load", () => {
      newMap.addSource("route", { type: "geojson", data: lineFrom([]) });
      newMap.addLayer({
        id: "route",
        type: "line",
        source: "route",
        paint: { "line-color": "#00614a", "line-width": 5 },
      });
      setMap(newMap);
    });

    return () => newMap.remove();
  }, []);

  // 2. Draw the trip whenever it changes
  useEffect(() => {
    if (!map) return;

    map.getSource<GeoJSONSource>("route")?.setData(lineFrom(trip?.route ?? []));
    if (!trip) return;

    const markers = [
      makePin("start", "Start", trip.route[0]),
      makePin("end", "Destination", trip.route[trip.route.length - 1]),
      ...trip.stops.map((stop) => {
        const isMeal = stop.name === trip.meal?.name;
        return makePin(
          isMeal ? "meal" : "charge",
          stop.name,
          [stop.longitude, stop.latitude],
          isMeal ? forkIcon : boltIcon,
        );
      }),
    ];
    markers.forEach((marker) => marker.addTo(map));

    const bounds = new LngLatBounds();
    trip.route.forEach((point) => bounds.extend(point));
    map.fitBounds(bounds, { padding: 50 });

    return () => markers.forEach((marker) => marker.remove());
  }, [map, trip]);

  return (
    <div className="map">
      <div ref={container} className="map-canvas" />
      {failed && <p className="map-error">This browser can't show the map, but trip planning still works.</p>}
    </div>
  );
}
