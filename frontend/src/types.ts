export type Stop = {
  name: string;
  mile: number;
  latitude: number;
  longitude: number;
};

export type Trip = {
  minutes: number;
  miles: number;
  stops: Stop[];
  meal: Stop | null;
  meal_delay: number | null;
  route: [number, number][];
};

export type Food = {
  name: string;
  cuisine: string;
  walk_minutes: number;
};