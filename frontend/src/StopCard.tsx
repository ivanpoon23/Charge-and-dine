import { useEffect, useState } from "react";
import { findFood } from "./api";
import { formatMinutes } from "./format";
import type { Food, TripStop } from "./types";

export default function StopCard({ stop, isMeal }: { stop: TripStop; isMeal: boolean }) {
  const [food, setFood] = useState<Food[] | null>(null);
  const [message, setMessage] = useState("");

  // "Lost Hills, CA - Tesla Supercharger" becomes "Lost Hills"
  const [town] = stop.name.split(/,? (?:CA )?- /);

  // The meal stop looks up its food by itself
  useEffect(() => {
    if (!isMeal) return;
    let current = true;
    findFood(stop)
      .then((places) => {
        if (current) setFood(places);
      })
      .catch(() => {
        if (current) setMessage("Couldn't load food for this stop");
      });
    return () => {
      current = false; // ignore the answer if a new trip replaced this one
    };
  }, [isMeal, stop]);

  const loadingMeal = isMeal && !food && !message;

  async function loadFood() {
    setMessage("Looking for food...");
    try {
      setFood(await findFood(stop));
      setMessage("");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Something went wrong");
    }
  }

  return (
    <li className="sign-row">
      <div className="sign-line">
        <span>{town}</span>
        <span>{Math.round(stop.mile)}</span>
      </div>
      <div className="sign-detail">
        <span>
          Arrive {formatMinutes(stop.arrive_after)} in
          <br />
          {isMeal ? "Charge and eat" : "Charge"} for {formatMinutes(stop.stay_minutes)}
        </span>
        {!food && !loadingMeal && <button onClick={loadFood}>Find food</button>}
      </div>
      {loadingMeal && <p className="services services-loading">Looking for food...</p>}
      {message && <p>{message}</p>}
      {food?.length === 0 && <p>No food within walking distance</p>}
      {food && food.length > 0 && (
        <ul className="services">
          {food.slice(0, 6).map((place) => (
            <li key={`${place.name}-${place.walk_minutes}`}>
              <span>{place.name}</span>
              <span>{place.walk_minutes} min walk</span>
            </li>
          ))}
        </ul>
      )}
    </li>
  );
}
