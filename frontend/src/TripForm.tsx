import type { FormEvent } from "react";

export type FormValues = {
  start: string;
  end: string;
  milesLeft: number;
  fullRange: number;
};

type Props = { busy: boolean; onSubmit: (values: FormValues) => void };

export default function TripForm({ busy, onSubmit }: Props) {
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); // stop the browser from reloading the page
    const form = new FormData(event.currentTarget);
    onSubmit({
      start: String(form.get("start")),
      end: String(form.get("end")),
      milesLeft: Number(form.get("milesLeft")),
      fullRange: Number(form.get("fullRange")),
    });
  }

  return (
    <form onSubmit={handleSubmit} className="trip-form">
      <label>
        From
        <input name="start" defaultValue="San Francisco" required />
      </label>
      <label>
        To
        <input name="end" defaultValue="Los Angeles" required />
      </label>
      <label>
        Miles left
        <input name="milesLeft" type="number" min="0" defaultValue="150" required />
      </label>
      <label>
        Full range (miles)
        <input name="fullRange" type="number" min="1" defaultValue="250" required />
      </label>
      <button disabled={busy}>{busy ? "Planning..." : "Plan trip"}</button>
    </form>
  );
}