export type Stop = {
  name: string;
  mile: number;
  latitude: number;
  longitude: number;
};

export type TripStop = Stop & {
  arrive_after: number;
  stay_minutes: number;
};

export type Trip = {
  minutes: number;
  miles: number;
  stops: TripStop[];
  meal: Stop | null;
  meal_delay: number | null;
  route: [number, number][];
};

export type Food = {
  name: string;
  cuisine: string;
  walk_minutes: number;
};