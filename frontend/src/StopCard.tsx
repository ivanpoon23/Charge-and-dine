import { useState } from "react";
import { findFood } from "./api";
import type { Food, Stop } from "./types";

export default function StopCard({ stop, isMeal }: { stop: Stop; isMeal: boolean }) {
  const [food, setFood] = useState<Food[] | null>(null);
  const [message, setMessage] = useState("");

  // "Lost Hills, CA - Tesla Supercharger" becomes a town and a station
  const [town, station] = stop.name.split(/,? (?:CA )?- /);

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
        <span>{isMeal ? "Charge and eat here" : (station ?? "Charge here")}</span>
        {!food && <button onClick={loadFood}>Find food</button>}
      </div>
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
