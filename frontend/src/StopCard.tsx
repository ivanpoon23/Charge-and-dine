import { useState } from "react";
import { findFood } from "./api";
import type { Food, Stop } from "./types";

export default function StopCard({ stop, isMeal }: { stop: Stop; isMeal: boolean }) {
  const [food, setFood] = useState<Food[] | null>(null);
  const [message, setMessage] = useState("");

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
    <li className="stop-card">
      {isMeal && "🍽️ Eat here: "}
      <strong>{stop.name}</strong> (mile {Math.round(stop.mile)}){" "}
      {!food && <button onClick={loadFood}>Find food</button>}
      {message && <p>{message}</p>}
      {food?.length === 0 && <p>No food within walking distance</p>}
      {food && food.length > 0 && (
        <ul>
          {food.slice(0, 8).map((place) => (
            <li key={`${place.name}-${place.walk_minutes}`}>
              {place.name} (about {place.walk_minutes} min walk) {place.cuisine}
            </li>
          ))}
        </ul>
      )}
    </li>
  );
}