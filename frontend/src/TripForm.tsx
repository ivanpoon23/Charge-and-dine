import type { SubmitEvent } from "react";

export type FormValues = {
  start: string;
  end: string;
  milesLeft: number;
  fullRange: number;
  mealAfter: number | null;
};

type Props = { busy: boolean; onSubmit: (values: FormValues) => void };

export default function TripForm({ busy, onSubmit }: Props) {
  function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault(); // stop the browser from reloading the page
    const form = new FormData(event.currentTarget);
    const mealHours = String(form.get("mealHours"));
    onSubmit({
      start: String(form.get("start")),
      end: String(form.get("end")),
      milesLeft: Number(form.get("milesLeft")),
      fullRange: Number(form.get("fullRange")),
      mealAfter: mealHours === "" ? null : Number(mealHours) * 60,
    });
  }

  return (
    <form onSubmit={handleSubmit} className="trip-form">
      <label className="wide">
        From
        <input name="start" defaultValue="San Francisco" required />
      </label>
      <label className="wide">
        To
        <input name="end" defaultValue="Los Angeles" required />
      </label>
      <label>
        Miles left
        <input name="milesLeft" type="number" min="0" defaultValue="150" required />
      </label>
      <label>
        Range at 100%
        <input name="fullRange" type="number" min="1" defaultValue="250" required />
      </label>
      <label>
        Hours until you eat (hrs)
        <input name="mealHours" type="number" min="0" step="0.5" placeholder="Optional" />
      </label>
      <button disabled={busy}>{busy ? "Planning..." : "Plan trip"}</button>
    </form>
  );
}