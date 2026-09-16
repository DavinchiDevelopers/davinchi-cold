"""
Lead enrichment strategy:
1. 2GIS catalog API  → phone, website, Instagram, email (best for RU/BY/KZ)
2. Overpass name lookup → grab ALL OSM tags (fallback / extra fields)
3. Website scraping  → if website found, extract email + social links
4. Instagram handle guess → try common name patterns
"""
import os
import httpx
import re
import asyncio
from urllib.parse import urlparse
from bs4 import BeautifulSoup

OVERPASS_URL = "https://maps.mail.ru/osm/tools/overpass/api/interpreter"
OVERPASS_FALLBACK = "https://overpass-api.de/api/interpreter"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

SOCIAL_SKIP = {"p", "explore", "accounts", "stories", "reels", "tv", "share", "sharer", "reel"}

CIS_COUNTRIES = {"ru", "by", "kz", "uz", "az", "ge", "am"}


# ─── helpers ──────────────────────────────────────────────────────────────────

def _extract_email(text: str) -> str:
    bad = {"example.com", "domain.com", "test.com", "sentry.io",
           "duckduckgo.com", "wixpress.com", "squarespace.com"}
    found = re.findall(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)
    for e in found:
        if not any(b in e for b in bad) and len(e) < 80 and "." in e.split("@")[1]:
            return e
    return ""


def _extract_instagram(urls: list[str]) -> str:
    for url in urls:
        if "instagram.com/" in url:
            m = re.search(r"instagram\.com/([a-zA-Z0-9_.]+)", url)
            if m and m.group(1) not in SOCIAL_SKIP:
                return f"https://instagram.com/{m.group(1)}"
    return ""


def _extract_whatsapp(text: str, urls: list[str]) -> str:
    for url in urls:
        if "wa.me/" in url:
            m = re.search(r"wa\.me/(\d+)", url)
            if m:
                return "+" + m.group(1)
    m = re.search(r"[Ww]hats[Aa]pp[\s:]+\+?([\d\s\-]{7,15})", text)
    if m:
        return "+" + re.sub(r"\D", "", m.group(1))
    return ""


def _slug(name: str) -> str:
    s = name.lower()
    s = re.sub(r"[^\w\s]", "", s)
    s = re.sub(r"\s+", "", s)
    return s


# ─── step 1: 2GIS catalog (best for RU/BY/KZ) ────────────────────────────────

async def _2gis_lookup(name: str, city: str, client: httpx.AsyncClient) -> dict:
    """Search 2GIS catalog API — returns phone, website, Instagram, email."""
    key = os.getenv("TWOGIS_API_KEY", "")
    if not key:
        return {}

    try:
        resp = await client.get(
            "https://catalog.api.2gis.com/3.0/items",
            params={
                "q": f"{name} {city}",
                "key": key,
                "fields": "items.contact_groups,items.links,items.schedule",
                "page_size": 3,
                "locale": "ru_RU",
            },
            timeout=10,
        )
        if resp.status_code != 200:
            return {}

        items = resp.json().get("result", {}).get("items", [])
        if not items:
            return {}

        item = items[0]
        result: dict = {}

        for group in item.get("contact_groups", []):
            for contact in group.get("contacts", []):
                ctype = contact.get("type", "")
                val = contact.get("value", "").strip()
                if not val:
                    continue
                if ctype == "phone" and not result.get("phone"):
                    result["phone"] = val
                elif ctype in ("website", "url") and not result.get("website"):
                    result["website"] = val
                elif ctype == "email" and not result.get("email"):
                    result["email"] = val
                elif ctype == "instagram" and not result.get("instagram"):
                    result["instagram"] = val
                elif ctype == "whatsapp" and not result.get("whatsapp"):
                    result["whatsapp"] = val

        for link in item.get("links", []):
            ltype = link.get("type", "")
            val = link.get("value", "").strip()
            if not val:
                continue
            if ltype == "official_site" and not result.get("website"):
                result["website"] = val
            elif ltype == "instagram" and not result.get("instagram"):
                result["instagram"] = val
            elif ltype == "vkontakte" and not result.get("vk"):
                result["vk"] = val

        return result
    except Exception:
        return {}


# ─── step 2: overpass name lookup ─────────────────────────────────────────────

async def _overpass_lookup(name: str, city: str, client: httpx.AsyncClient) -> dict:
    """Search OSM by name to get all contact tags."""
    query = f"""
[out:json][timeout:20];
(
  node["name"~"{name}",i];
  way["name"~"{name}",i];
)->.all;
.all out tags;
"""
    result = {}
    for url in [OVERPASS_URL, OVERPASS_FALLBACK]:
        try:
            resp = await client.post(
                url,
                data={"data": query},
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=25,
            )
            if resp.status_code != 200:
                continue
            data = resp.json()
            for el in data.get("elements", []):
                tags = el.get("tags", {})
                el_name = (tags.get("name") or tags.get("name:en") or "").lower()
                if name.lower() not in el_name and el_name not in name.lower():
                    continue
                for field, keys in [
                    ("website",      ["website", "contact:website", "url"]),
                    ("email",        ["email", "contact:email"]),
                    ("phone",        ["phone", "contact:phone", "contact:mobile"]),
                    ("instagram",    ["contact:instagram", "brand:instagram", "social:instagram"]),
                    ("facebook",     ["contact:facebook", "brand:facebook"]),
                    ("whatsapp",     ["contact:whatsapp", "phone:whatsapp"]),
                    ("opening_hours",["opening_hours"]),
                    ("telegram",     ["contact:telegram"]),
                ]:
                    for k in keys:
                        v = tags.get(k, "")
                        if v and not result.get(field):
                            result[field] = v
                if result:
                    break
            break
        except Exception:
            continue
    return result


# ─── step 3: website scraping ─────────────────────────────────────────────────

async def _scrape_website(url: str, client: httpx.AsyncClient) -> dict:
    """Scrape a business website for email, Instagram, WhatsApp, Facebook."""
    result = {}
    try:
        resp = await client.get(url, headers=HEADERS, timeout=12)
        text = resp.text
        urls_on_page = re.findall(r'href=["\']([^"\']+)["\']', text)
        full_urls = [u for u in urls_on_page if u.startswith("http")]

        email = _extract_email(text)
        if email:
            result["email"] = email

        ig = _extract_instagram(full_urls)
        if ig:
            result["instagram"] = ig

        wa = _extract_whatsapp(text, urls_on_page)
        if wa:
            result["whatsapp"] = wa

        for u in full_urls:
            if "facebook.com/" in u and "/sharer" not in u and "/share" not in u:
                m = re.search(r"facebook\.com/([a-zA-Z0-9._%\-]+)", u)
                if m and m.group(1) not in ("share", "dialog", "sharer", "plugins", "tr", "photo", "watch"):
                    result["facebook"] = f"https://facebook.com/{m.group(1)}"
                    break

        if not result.get("email"):
            mailtos = re.findall(r"mailto:([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})", text)
            if mailtos:
                result["email"] = mailtos[0]

    except Exception:
        pass
    return result


# ─── step 4: instagram handle guessing ────────────────────────────────────────

async def _guess_instagram(name: str, city: str, client: httpx.AsyncClient) -> str:
    """Try common Instagram handle patterns for a business."""
    base = _slug(name)
    city_slug = _slug(city)
    candidates = [
        base,
        f"{base}.{city_slug}",
        f"{base}_{city_slug}",
        f"{base}official",
        f"{base}.official",
    ]
    for handle in candidates[:3]:
        try:
            resp = await client.head(
                f"https://www.instagram.com/{handle}/",
                headers={**HEADERS, "Accept": "text/html"},
                timeout=8,
            )
            if resp.status_code == 200:
                return f"https://instagram.com/{handle}"
        except Exception:
            pass
        await asyncio.sleep(0.5)
    return ""


# ─── main entry point ─────────────────────────────────────────────────────────

async def enrich_lead(
    name: str,
    city: str,
    country: str = "",
    existing: dict | None = None,
) -> dict:
    """
    Enrich a lead. `existing` contains current field values so we skip
    fields that are already filled.
    """
    existing = existing or {}
    result: dict = {}

    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:

        # Step 1: 2GIS — best data for CIS markets (needs TWOGIS_API_KEY in .env)
        twogis = await _2gis_lookup(name, city, client)
        for field, val in twogis.items():
            if val and not existing.get(field):
                result[field] = val

        # Step 2: Overpass (OSM) — fills gaps, works without API key
        osm = await _overpass_lookup(name, city, client)
        for field, val in osm.items():
            if val and not result.get(field) and not existing.get(field):
                result[field] = val

        # Step 3: Scrape website for email, Instagram, WhatsApp, Facebook
        website = result.get("website") or existing.get("website")
        if website:
            site_data = await _scrape_website(website, client)
            for field, val in site_data.items():
                if val and not result.get(field) and not existing.get(field):
                    result[field] = val

        # Step 4: Guess Instagram if still missing
        if not result.get("instagram") and not existing.get("instagram"):
            ig = await _guess_instagram(name, city, client)
            if ig:
                result["instagram"] = ig

    return result
