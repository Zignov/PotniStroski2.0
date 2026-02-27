import httpx


class DistanceServiceError(Exception):
    pass


USER_AGENT = "PotniStroskiApp/1.0 (development)"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OSRM_ROUTE_URL = "https://router.project-osrm.org/route/v1/driving/{coords}"


async def geocode_place(query: str) -> tuple[float, float]:
    params = {
        "q": query,
        "format": "jsonv2",
        "limit": 1,
    }
    headers = {
        "User-Agent": USER_AGENT,
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(NOMINATIM_URL, params=params, headers=headers)

    if response.status_code != 200:
        raise DistanceServiceError("Napaka pri geokodiranju lokacije.")

    data = response.json()
    if not data:
        raise DistanceServiceError(f"Lokacije ni bilo mogoče najti: {query}")

    lat = float(data[0]["lat"])
    lon = float(data[0]["lon"])
    return lat, lon


async def calculate_route_data(origin: str, destination: str, round_trip: bool = False) -> tuple[float, int]:
    origin_lat, origin_lon = await geocode_place(origin)
    dest_lat, dest_lon = await geocode_place(destination)

    coords = f"{origin_lon},{origin_lat};{dest_lon},{dest_lat}"
    url = OSRM_ROUTE_URL.format(coords=coords)

    params = {
        "overview": "false",
    }

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(url, params=params)

    if response.status_code != 200:
        raise DistanceServiceError("Napaka pri izračunu razdalje.")

    data = response.json()
    routes = data.get("routes", [])
    if not routes:
        raise DistanceServiceError("Ni bilo mogoče izračunati poti med lokacijama.")

    route = routes[0]
    distance_meters = route["distance"]
    duration_seconds = route["duration"]

    if round_trip:
        distance_meters *= 2
        duration_seconds *= 2

    distance_km = round(distance_meters / 1000, 2)
    duration_minutes = max(1, round(duration_seconds / 60))

    return distance_km, duration_minutes