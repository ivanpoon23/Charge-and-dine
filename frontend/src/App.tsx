import { useState } from "react";
import "./App.css";
import TripForm from "./TripForm";
import type { FormValues } from "./TripForm";
import TripMap from "./TripMap";
import type { Trip } from "./types";
import { findPlace, request } from "./api";
import StopCard from "./StopCard";



export default function App() {
  const [trip, setTrip] = useState<Trip | null>(null);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  async function planTrip(values: FormValues) {
    setBusy(true);
    setMessage("");
    try {
      const [start, end] = await Promise.all([findPlace(values.start), findPlace(values.end)]);
      const newTrip = await request("/trips", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          start,
          end,
          miles_left: values.milesLeft,
          full_range: values.fullRange,
        }),
      });
      setTrip(newTrip);
    } catch (error) {
      setTrip(null);
      setMessage(error instanceof Error ? error.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      <h1>Charge and Dine</h1>
      <TripForm busy={busy} onSubmit={planTrip} />
      {message && <p role="alert">{message}</p>}
      <TripMap trip={trip} />
      {trip && (
        <ol>
          {trip.stops.map((stop) => (
            <StopCard key={stop.name} stop={stop} />
          ))}
        </ol>
      )}
    </main>
  );
}