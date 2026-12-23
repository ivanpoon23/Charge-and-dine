import os

import httpx
from dotenv import load_dotenv
from functools import lru_cache

load_dotenv()  # reads your .env file

STATIONS_URL = "https://developer.nlr.gov/api/alt-fuel-stations/v1.json"

TESLA_PLUGS = {"TESLA"}


def max_power_kw(station, plugs=TESLA_PLUGS):
    best = 0
    for unit in station.get("ev_charging_units") or []:
        for plug, connector in unit["connectors"].items():
            if plug not in plugs:
                continue
            power = connector["power_kw"]
            if power is not None and power > best:
                best = power
    return best

@lru_cache
def fetch_stations(limit="all"):
    response = httpx.get(
        STATIONS_URL,
        params={
            "fuel_type": "ELEC",
            "state": "CA",
            "status": "E",  # E = open
            "access": "public",
            "ev_charging_level": "dc_fast",
            "limit": limit,
        },
        headers={"X-Api-Key": os.environ["NLR_API_KEY"]},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["fuel_stations"]

if __name__ == "__main__":
    for station in fetch_stations(limit=5):
        print(station["station_name"], station["latitude"],
              station["longitude"], max_power_kw(station))