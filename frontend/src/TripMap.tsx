import { useEffect, useRef } from "react";
import { Map as MapLibreMap } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";

export default function TripMap() {
  const container = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!container.current) return;

    const map = new MapLibreMap({
      container: container.current,
      style: "https://tiles.openfreemap.org/styles/liberty",
      center: [-120.5, 36], // longitude first, like your route
      zoom: 5.5,
    });

    return () => map.remove();
  }, []);

  return <div ref={container} style={{ width: "100%", height: "70vh" }} />;
}