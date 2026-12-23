import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from places import find_place
from food import food_near
from pathlib import Path
from fastapi.staticfiles import StaticFiles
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
    meal_after: float | None = Field(default=None, ge=0)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/trips")
def create_trip(trip: TripRequest):
    start = (trip.start.longitude, trip.start.latitude)
    end = (trip.end.longitude, trip.end.latitude)
    try:
        result = plan_real_trip(start, end, trip.miles_left, trip.full_range, trip.meal_after)
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Map or charger service failed")
    if result is None:
        raise HTTPException(status_code=404, detail="No possible trip")
    return result

@app.get("/places")
def get_place(text: str):
    try:
        place = find_place(text)
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Place search failed")
    if place is None:
        raise HTTPException(status_code=404, detail=f"Couldn't find {text} in California")
    return place

@app.get("/food")
def get_food(latitude: float, longitude: float):
    try:
        return food_near(latitude, longitude)
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Food search is busy, try again in a minute")
    
STATIC = Path(__file__).parent / "static"
if STATIC.exists():
    app.mount("/", StaticFiles(directory=STATIC, html=True))