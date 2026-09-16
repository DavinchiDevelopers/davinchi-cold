"""
Overpass API scraper (OpenStreetMap) — no API key required.
Finds businesses by OSM tags within a city bounding box.
"""
import httpx
import asyncio
from typing import Optional

OVERPASS_SERVERS = [
    "https://lz4.overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]

# City bounding boxes: (south, west, north, east)
CITY_BBOX: dict[str, tuple[float, float, float, float]] = {
    # Turkey
    "Istanbul":   (40.80, 28.50, 41.30, 29.50),
    "Ankara":     (39.75, 32.55, 40.05, 33.05),
    "Izmir":      (38.30, 26.90, 38.60, 27.30),
    "Antalya":    (36.75, 30.55, 36.98, 30.85),
    "Bursa":      (40.10, 28.85, 40.30, 29.20),
    "Samsun":     (41.22, 36.20, 41.40, 36.45),
    "Gaziantep":  (36.95, 37.25, 37.15, 37.55),
    "Konya":      (37.80, 32.40, 38.00, 32.65),
    "Adana":      (36.95, 35.25, 37.10, 35.45),
    "Mersin":     (36.75, 34.55, 36.90, 34.80),
    "Kayseri":    (38.65, 35.40, 38.85, 35.65),
    "Eskisehir":  (39.72, 30.45, 39.85, 30.65),
    "Trabzon":    (40.95, 39.65, 41.10, 39.90),
    # Russia
    "Москва":             (55.57, 37.32, 55.92, 37.85),
    "Санкт-Петербург":    (59.83, 30.10, 60.09, 30.55),
    "Новосибирск":        (54.80, 82.80, 55.15, 83.10),
    "Екатеринбург":       (56.72, 60.45, 56.96, 60.80),
    "Казань":             (55.72, 49.00, 55.88, 49.30),
    "Краснодар":          (45.00, 38.90, 45.17, 39.10),
    # UAE
    "Dubai":      (24.99, 55.10, 25.40, 55.60),
    "Abu Dhabi":  (24.35, 54.25, 24.55, 54.55),
    "Sharjah":    (25.28, 55.35, 25.45, 55.55),
    # Saudi Arabia
    "Riyadh":     (24.55, 46.55, 24.85, 46.90),
    "Jeddah":     (21.35, 39.10, 21.65, 39.35),
    # Egypt
    "Cairo":      (29.95, 31.15, 30.20, 31.55),
    "Alexandria": (31.10, 29.80, 31.35, 30.10),
    # Kazakhstan
    "Алматы":     (43.13, 76.73, 43.40, 77.10),
    "Астана":     (51.07, 71.33, 51.25, 71.58),
    # Belarus
    "Минск":      (53.82, 27.39, 53.98, 27.70),
    "Брест":      (52.05, 23.62, 52.15, 23.85),
    "Гродно":     (53.63, 23.72, 53.72, 23.90),
    "Витебск":    (55.16, 30.10, 55.24, 30.25),
    "Могилёв":    (53.85, 30.28, 53.95, 30.43),
    "Гомель":     (52.39, 30.92, 52.49, 31.07),
    # Russia extra cities
    "Сочи":           (43.50, 39.62, 43.65, 39.90),
    "Уфа":            (54.68, 55.90, 54.82, 56.10),
    "Ростов-на-Дону": (47.18, 39.60, 47.32, 39.82),
    "Нижний Новгород":(56.20, 43.75, 56.37, 44.08),
    "Самара":         (53.13, 50.10, 53.28, 50.35),
    # Qatar
    "Doha":           (25.20, 51.45, 25.40, 51.65),
    "Al Rayyan":      (25.22, 51.35, 25.35, 51.52),
    "Al Wakrah":      (25.14, 51.57, 25.22, 51.67),
    # Kuwait
    "Kuwait City":    (29.30, 47.90, 29.45, 48.10),
    "Hawalli":        (29.31, 47.98, 29.37, 48.05),
    "Salmiya":        (29.32, 48.07, 29.37, 48.12),
    # Oman
    "Muscat":         (23.53, 58.38, 23.72, 58.62),
    "Salalah":        (16.95, 53.98, 17.10, 54.15),
    "Sohar":          (24.33, 56.68, 24.42, 56.78),
    # Bahrain
    "Manama":         (26.19, 50.55, 26.26, 50.63),
    "Riffa":          (26.09, 50.52, 26.16, 50.60),
    "Muharraq":       (26.24, 50.60, 26.30, 50.67),
    # Jordan
    "Amman":          (31.87, 35.80, 32.10, 36.05),
    "Zarqa":          (32.04, 36.05, 32.14, 36.15),
    "Irbid":          (32.52, 35.82, 32.60, 35.92),
    "Aqaba":          (29.48, 34.97, 29.56, 35.02),
    # Morocco
    "Casablanca":     (33.49, -7.72, 33.66, -7.50),
    "Rabat":          (33.94, -6.90, 34.03, -6.79),
    "Marrakech":      (31.59, -8.07, 31.67, -7.97),
    "Fez":            (33.98, -5.05, 34.07, -4.96),
    "Tangier":        (35.73, -5.85, 35.80, -5.77),
    # Lebanon
    "Beirut":         (33.84, 35.47, 33.92, 35.56),
    "Tripoli":        (34.42, 35.82, 34.48, 35.88),
    "Sidon":          (33.54, 35.35, 33.58, 35.40),
    # Uzbekistan
    "Tashkent":       (41.23, 69.15, 41.40, 69.38),
    "Samarkand":      (39.60, 66.92, 39.72, 67.05),
    "Bukhara":        (39.74, 64.38, 39.80, 64.47),
    "Namangan":       (40.97, 71.60, 41.05, 71.72),
    "Ташкент":        (41.23, 69.15, 41.40, 69.38),
    "Самарканд":      (39.60, 66.92, 39.72, 67.05),
    "Бухара":         (39.74, 64.38, 39.80, 64.47),
    "Наманган":       (40.97, 71.60, 41.05, 71.72),
    "Андижан":        (40.71, 72.29, 40.80, 72.40),
    "Фергана":        (40.37, 71.73, 40.43, 71.82),
    # Ireland
    "Dublin":         (53.23, -6.45, 53.42, -6.08),
    "Cork":           (51.84, -8.60, 51.93, -8.38),
    "Galway":         (53.24, -9.12, 53.32, -8.90),
    "Limerick":       (52.62, -8.70, 52.70, -8.55),
    "Waterford":      (52.24, -7.17, 52.28, -7.08),
    "Drogheda":       (53.70, -6.38, 53.74, -6.33),
    "Kilkenny":       (52.63, -7.28, 52.66, -7.23),
    # Azerbaijan
    "Baku":           (40.32, 49.75, 40.48, 49.97),
    "Ganja":          (40.65, 46.32, 40.72, 46.41),
    "Sumqayit":       (40.56, 49.60, 40.62, 49.70),
    # Georgia
    "Tbilisi":        (41.65, 44.72, 41.80, 44.90),
    "Batumi":         (41.60, 41.60, 41.66, 41.68),
    "Kutaisi":        (42.24, 42.67, 42.30, 42.73),
    # Indonesia
    "Jakarta":        (-6.37, 106.69, -6.07, 107.00),
    "Surabaya":       (-7.35, 112.65, -7.15, 112.85),
    "Medan":          (3.52, 98.60, 3.72, 98.80),
    "Bali":           (-8.85, 115.07, -8.55, 115.37),
    "Bandung":        (-6.98, 107.52, -6.84, 107.70),
    # Pakistan
    "Karachi":        (24.79, 66.94, 25.10, 67.25),
    "Lahore":         (31.40, 74.20, 31.65, 74.50),
    "Islamabad":      (33.63, 72.96, 33.78, 73.18),
    "Faisalabad":     (31.37, 72.95, 31.50, 73.10),
}

# OSM tags for each niche category
NICHE_OSM_TAGS: dict[str, list[tuple[str, str]]] = {
    "beauty":       [("shop", "hairdresser"), ("shop", "beauty"), ("shop", "cosmetics"),
                     ("amenity", "beauty_shop"), ("shop", "nail_salon"), ("amenity", "spa")],
    "flowers":      [("shop", "florist")],
    "fashion":      [("shop", "clothes"), ("shop", "fashion"), ("shop", "boutique"),
                     ("shop", "shoes"), ("shop", "men_clothes"), ("shop", "women_clothes")],
    "restaurants":  [("amenity", "restaurant"), ("amenity", "cafe"), ("amenity", "fast_food"),
                     ("amenity", "food_court")],
    "events":       [("amenity", "events_venue"), ("leisure", "wedding_hall"),
                     ("shop", "party"), ("amenity", "banquet_hall")],
    "dental":       [("amenity", "dentist"), ("amenity", "clinic"), ("amenity", "doctors"),
                     ("healthcare", "clinic")],
    "automotive":   [("shop", "car"), ("shop", "car_dealer"), ("amenity", "car_wash"),
                     ("shop", "car_repair"), ("amenity", "vehicle_inspection")],
    "retail":       [("shop", "general"), ("shop", "electronics"), ("shop", "furniture"),
                     ("shop", "hardware"), ("shop", "gift")],
    "hotels":       [("tourism", "hotel"), ("tourism", "guest_house"), ("tourism", "hostel"),
                     ("tourism", "motel"), ("tourism", "apartment")],
    "construction": [("office", "construction"), ("shop", "building_material"),
                     ("craft", "builder"), ("office", "contractor")],
    "education":    [("amenity", "language_school"), ("amenity", "driving_school"),
                     ("amenity", "training"), ("office", "educational_institution")],
    "realestate":   [("office", "estate_agent"), ("office", "real_estate"),
                     ("amenity", "real_estate_agency")],
    "barber":       [("shop", "hairdresser"), ("shop", "barber"),
                     ("amenity", "barber")],
    "clinics":      [("amenity", "clinic"), ("amenity", "doctors"), ("amenity", "hospital"),
                     ("healthcare", "clinic"), ("healthcare", "centre")],
    "cleaning":     [("shop", "dry_cleaning"), ("craft", "dry_cleaning"),
                     ("amenity", "laundry"), ("shop", "laundry")],
    "autoservice":  [("shop", "car_repair"), ("craft", "car_repair"),
                     ("amenity", "car_wash"), ("shop", "tyres"),
                     ("amenity", "vehicle_inspection")],
    "bakery":       [("shop", "bakery"), ("shop", "confectionery"), ("shop", "pastry")],
    "homebaking":   [("shop", "bakery"), ("shop", "confectionery"), ("shop", "pastry")],
    "fishmarket":   [("shop", "seafood"), ("shop", "fish"),
                     ("amenity", "fish_and_chips")],
}


def _build_query(tags: list[tuple[str, str]], bbox: tuple) -> str:
    s, w, n, e = bbox
    bbox_str = f"({s},{w},{n},{e})"
    lines = []
    for key, val in tags:
        lines.append(f'  node["{key}"="{val}"]{bbox_str};')
        lines.append(f'  way["{key}"="{val}"]{bbox_str};')
    union = "\n".join(lines)
    return f'[out:json][timeout:30];\n(\n{union}\n);\nout center tags;'


def _parse_element(el: dict, city: str, country: str, country_code: str, category: str) -> Optional[dict]:
    tags = el.get("tags", {})
    name = (tags.get("name") or tags.get("name:en") or tags.get("name:tr")
            or tags.get("name:ar") or tags.get("name:ru") or "").strip()
    if not name:
        return None

    phone = tags.get("phone") or tags.get("contact:phone") or tags.get("contact:mobile") or ""
    phone = phone.replace(" ", "").replace("-", "")

    lat = el.get("lat") or (el.get("center") or {}).get("lat")
    lon = el.get("lon") or (el.get("center") or {}).get("lon")
    maps_url = f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}" if lat else ""

    def clean_instagram(url: str) -> str:
        if not url:
            return ""
        url = url.strip().rstrip("/")
        if "instagram.com/" in url:
            return url
        if url.startswith("@"):
            return f"https://instagram.com/{url[1:]}"
        return f"https://instagram.com/{url}"

    instagram_raw = (tags.get("contact:instagram") or tags.get("brand:instagram")
                     or tags.get("social:instagram") or "")
    whatsapp = (tags.get("contact:whatsapp") or tags.get("phone:whatsapp") or "").replace(" ", "")
    facebook = tags.get("contact:facebook") or tags.get("brand:facebook") or ""

    return {
        "name": name,
        "phone": phone,
        "address": tags.get("addr:full") or tags.get("addr:street", ""),
        "city": city,
        "country": country,
        "country_code": country_code,
        "website": tags.get("website") or tags.get("contact:website") or "",
        "email": tags.get("email") or tags.get("contact:email") or "",
        "instagram": clean_instagram(instagram_raw),
        "whatsapp": whatsapp,
        "facebook": facebook,
        "opening_hours": tags.get("opening_hours") or "",
        "category": category,
        "rating": None,
        "reviews_count": None,
        "source": "openstreetmap",
        "maps_url": maps_url,
    }


async def scrape_overpass(
    niche_key: str,
    city: str,
    country_code: str,
    country_name: str,
    max_results: int = 100,
) -> list[dict]:
    bbox = CITY_BBOX.get(city)
    if not bbox:
        return []

    tags = NICHE_OSM_TAGS.get(niche_key, [])
    if not tags:
        return []

    query = _build_query(tags, bbox)

    import urllib.parse
    params = "?data=" + urllib.parse.quote(query)
    headers = {"User-Agent": "DaVinchi-ColdOutreach/1.0"}
    async with httpx.AsyncClient(timeout=35) as client:
        for url in OVERPASS_SERVERS:
            try:
                resp = await client.get(url + params, headers=headers)
                if resp.status_code != 200:
                    continue
                data = resp.json()
                break
            except Exception:
                continue
        else:
            return []

    results = []
    seen = set()
    for el in data.get("elements", []):
        item = _parse_element(el, city, country_name, country_code, niche_key)
        if item and item["name"] not in seen:
            seen.add(item["name"])
            results.append(item)
            if len(results) >= max_results:
                break

    return results


def scrape_overpass_sync(
    niche_key: str,
    city: str,
    country_code: str,
    country_name: str,
    max_results: int = 100,
) -> list[dict]:
    return asyncio.run(scrape_overpass(niche_key, city, country_code, country_name, max_results))
