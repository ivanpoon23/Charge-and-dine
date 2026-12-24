import { useEffect, useRef, useState } from "react";
import "./App.css";
import TripForm from "./TripForm";
import type { FormValues } from "./TripForm";
import TripMap from "./TripMap";
import type { Trip } from "./types";
import { findPlace, request } from "./api";
import StopCard from "./StopCard";



export default function App() {
  const [trip, setTrip] = useState<Trip | null>(null);
  const [destination, setDestination] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const signRef = useRef<HTMLElement>(null);

  // On a phone the result is below the form, so bring it into view
  useEffect(() => {
    if (trip && window.matchMedia("(max-width: 800px)").matches) {
      signRef.current?.scrollIntoView();
    }
  }, [trip]);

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
          meal_after: values.mealAfter,
        }),
      });
      setTrip(newTrip);
      setDestination(end.name.split(",")[0]);
      if (values.mealAfter !== null && !newTrip.meal) {
        setMessage("No charging stop fits that mealtime, so here's the fastest trip");
      }
    } catch (error) {
      setTrip(null);
      setMessage(error instanceof Error ? error.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="app">
      <section className="panel">
        <h1>Charge and Dine</h1>
        <TripForm busy={busy} onSubmit={planTrip} />
        {message && <p className="alert" role="alert">{message}</p>}
        {!trip && !message && (
          <section className="sign">
            <div className="sign-face">
              <h2>{busy ? "Finding your stops" : "Eat while you charge"}</h2>
              <p className="sign-summary">
                {busy
                  ? "This can take a few seconds."
                  : "Enter a California trip to see where to stop, charge and eat."}
              </p>
            </div>
          </section>
        )}
        {trip && (
          <section className="sign" ref={signRef}>
            <div className="sign-face">
              <h2>
                {Math.floor(trip.minutes / 60)} hr {Math.round(trip.minutes % 60)} min
              </h2>
              <p className="sign-summary">
                including charging
                {trip.meal_delay !== null && (
                  <strong>Your meal adds {Math.round(trip.meal_delay)} min</strong>
                )}
              </p>
              <ol>
                {trip.stops.map((stop) => (
                  <StopCard key={stop.name} stop={stop} isMeal={stop.name === trip.meal?.name} />
                ))}
                <li className="sign-row sign-line">
                  <span>{destination}</span>
                  <span>{Math.round(trip.miles)}</span>
                </li>
              </ol>
            </div>
          </section>
        )}
      </section>
      <TripMap trip={trip} />
    </main>
  );
}
