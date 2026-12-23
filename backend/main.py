import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from chargers import plan_real_trip

app = FastAPI()


class Location(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class TripRequest(BaseModel):
    start: Location
    end: Location
    miles_left: float = Field(ge=0)
    full_range: float = Field(gt=0)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/trips")
def create_trip(trip: TripRequest):
    start = (trip.start.longitude, trip.start.latitude)
    end = (trip.end.longitude, trip.end.latitude)
    try:
        result = plan_real_trip(start, end, trip.miles_left, trip.full_range)
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Map or charger service failed")
    if result is None:
        raise HTTPException(status_code=404, detail="No possible trip")
    return result