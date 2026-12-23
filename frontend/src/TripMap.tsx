import { useEffect, useRef, useState } from "react";
import { GeoJSONSource, LngLatBounds, Map as MapLibreMap, Marker, Popup, setWorkerUrl } from "maplibre-gl";
import workerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url";
import type { Trip } from "./types";
import "maplibre-gl/dist/maplibre-gl.css";
setWorkerUrl(workerUrl);

function lineFrom(coordinates: [number, number][]) {
  return {
    type: "Feature" as const,
    properties: {},
    geometry: { type: "LineString" as const, coordinates },
  };
}

export default function TripMap({ trip }: { trip: Trip | null }) {
  const container = useRef<HTMLDivElement>(null);
  const [map, setMap] = useState<MapLibreMap | null>(null);

  // 1. Create the map once, with an empty route line
  useEffect(() => {
    if (!container.current) return;

    const newMap = new MapLibreMap({
      container: container.current,
      style: "https://tiles.openfreemap.org/styles/liberty",
      center: [-120.5, 36],
      zoom: 5.5,
    });

    newMap.on("load", () => {
      newMap.addSource("route", { type: "geojson", data: lineFrom([]) });
      newMap.addLayer({
        id: "route",
        type: "line",
        source: "route",
        paint: { "line-color": "#2563eb", "line-width": 5 },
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

    const markers = trip.stops.map((stop) =>
      new Marker({ color: stop.name === trip.meal?.name ? "#ea580c" : "#2563eb" })
        .setLngLat([stop.longitude, stop.latitude])
        .setPopup(new Popup().setText(stop.name))
        .addTo(map),
    );

    const bounds = new LngLatBounds();
    trip.route.forEach((point) => bounds.extend(point));
    map.fitBounds(bounds, { padding: 50 });

    return () => markers.forEach((marker) => marker.remove());
  }, [map, trip]);

  return <div ref={container} style={{ width: "100%", height: "70vh" }} />;
}