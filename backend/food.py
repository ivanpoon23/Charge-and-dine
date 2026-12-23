from functools import lru_cache

import httpx

from routes import distance_miles

FOOD_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "ChargeAndDine/1.0 (+https://github.com/ivanpoon23/Charge-and-dine)"}


@lru_cache(maxsize=500)
def food_near(latitude, longitude):
    """Return places to eat within 800 meters, closest first."""
    query = f"""
    [out:json][timeout:25];
    nwr(around:800,{latitude},{longitude})
      ["amenity"~"^(restaurant|fast_food|cafe)$"]["name"];
    out center;
    """
    response = httpx.post(FOOD_URL, data={"data": query}, headers=HEADERS, timeout=30)
    response.raise_for_status()

    places = []
    for item in response.json()["elements"]:
        spot = item.get("center", item)  # buildings have a "center"
        miles = distance_miles((longitude, latitude), (spot["lon"], spot["lat"]))
        places.append({
            "name": item["tags"]["name"],
            "cuisine": item["tags"].get("cuisine", ""),
            "walk_minutes": round(miles * 20),  # 3 mph = 20 minutes per mile
        })
    return sorted(places, key=lambda p: p["walk_minutes"])