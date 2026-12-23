import { useState } from "react";
import TripMap from "./TripMap";
import type { Trip } from "./types";

const REQUEST = {
  start: { latitude: 37.7749, longitude: -122.4194 },
  end: { latitude: 34.0522, longitude: -118.2437 },
  miles_left: 150,
  full_range: 250,
};

export default function App() {
  const [trip, setTrip] = useState<Trip | null>(null);
  const [message, setMessage] = useState("");

  async function planTrip() {
    setMessage("Planning...");
    try {
      const response = await fetch("/trips", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(REQUEST),
      });
      const data = await response.json();
      if (!response.ok) {
        setMessage(typeof data.detail === "string" ? data.detail : "Check your trip details");
        return;
      }
      setTrip(data);
      setMessage("");
    } catch {
      setMessage("Could not reach the server");
    }
  }

  return (
    <main>
      <h1>Charge and Dine</h1>
      <button onClick={planTrip}>Plan SF to LA</button>
      <p>{message}</p>
      <TripMap trip={trip} />
      {trip && (
        <ol>
          {trip.stops.map((stop) => (
            <li key={stop.name}>
              {stop.name} (mile {Math.round(stop.mile)})
            </li>
          ))}
        </ol>
      )}
    </main>
  );
}