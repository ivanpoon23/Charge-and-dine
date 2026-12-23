import os

import httpx
from dotenv import load_dotenv

load_dotenv()

SEARCH_URL = "https://api.heigit.org/pelias/v1/search"


def find_place(text):
    """Return the first California match, or None."""
    response = httpx.get(
        SEARCH_URL,
        params={
            "text": text,
            "size": 10,
            # a box around California
            "boundary.rect.min_lat": 32.5,
            "boundary.rect.max_lat": 42.0,
            "boundary.rect.min_lon": -124.5,
            "boundary.rect.max_lon": -114.1,
        },
        headers={"Authorization": os.environ["ORS_API_KEY"]},
        timeout=30,
    )
    response.raise_for_status()
    for place in response.json()["features"]:
        if place["properties"].get("region") == "California":
            longitude, latitude = place["geometry"]["coordinates"]
            return {
                "name": place["properties"]["label"],
                "latitude": latitude,
                "longitude": longitude,
            }
    return None