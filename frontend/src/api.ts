import type { Food, Stop } from "./types";

export async function request(url: string, options?: RequestInit) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Check your trip details");
  }
  return data;
}

export function findPlace(text: string) {
  return request(`/places?text=${encodeURIComponent(text)}`);
}

export function findFood(stop: Stop): Promise<Food[]> {
  return request(`/food?latitude=${stop.latitude}&longitude=${stop.longitude}`);
}