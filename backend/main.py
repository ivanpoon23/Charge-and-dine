from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from planner import Charger, fastest_trip_dijkstra

app = FastAPI()

CHARGERS = [
    Charger("A", 60),
    Charger("B", 110),
    Charger("C", 130),
    Charger("D", 210),
]


class TripRequest(BaseModel):
    destination: float = Field(gt=0)
    miles_left: float = Field(ge=0)
    full_range: float = Field(gt=0)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/trips")
def create_trip(trip: TripRequest):
    result = fastest_trip_dijkstra(
        CHARGERS, trip.destination, trip.miles_left, trip.full_range
    )
    if result is None:
        raise HTTPException(status_code=404, detail="No possible trip")
    minutes, stops = result
    return {"minutes": minutes, "stops": stops}