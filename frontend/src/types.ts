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
  route: [number, number][];
};