"""
Google Maps scraper using Playwright (no API key needed).
Falls back to Places API if GOOGLE_MAPS_API_KEY is set.
"""
import asyncio
import re
import httpx
from playwright.async_api import async_playwright, Page
from config import GOOGLE_MAPS_API_KEY


GOOGLE_SEARCH_URL = "https://www.google.com/maps/search/{query}+{city}"


def _clean_phone(raw: str) -> str:
    if not raw:
        return ""
    digits = re.sub(r"[^\d+]", "", raw)
    return digits if len(digits) >= 7 else ""


async def scrape_google_maps(
    query: str,
    city: str,
    country_code: str,
    country_name: str,
    max_results: int = 50,
) -> list[dict]:
    if GOOGLE_MAPS_API_KEY:
        return await _scrape_via_api(query, city, country_code, country_name, max_results)
    return await _scrape_via_playwright(query, city, country_code, country_name, max_results)


async def _scrape_via_playwright(
    query: str,
    city: str,
    country_code: str,
    country_name: str,
    max_results: int,
) -> list[dict]:
    results = []
    url = GOOGLE_SEARCH_URL.format(
        query=query.replace(" ", "+"),
        city=city.replace(" ", "+")
    )

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"]
        )
        ctx = await browser.new_context(
            viewport={"width": 1280, "height": 900},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            locale="en-US",
        )
        page = await ctx.new_page()

        # Dismiss cookie banner if present
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(2500)

        try:
            accept_btn = page.get_by_role("button", name=re.compile(r"Accept|Agree|OK", re.I))
            if await accept_btn.count():
                await accept_btn.first.click()
                await page.wait_for_timeout(1000)
        except Exception:
            pass

        collected = set()
        scroll_count = 0
        max_scrolls = max(15, max_results // 3)

        while len(results) < max_results and scroll_count < max_scrolls:
            # Find listing cards
            cards = await page.query_selector_all("[role='article'] a[href*='/maps/place']")
            if not cards:
                cards = await page.query_selector_all("a[href*='/maps/place/']")

            for card in cards:
                try:
                    href = await card.get_attribute("href") or ""
                    aria = await card.get_attribute("aria-label") or ""
                    name = aria.strip() or ""

                    if not name or name in collected:
                        continue

                    await card.click()
                    await page.wait_for_timeout(2000)

                    biz = await _extract_google_details(page)
                    biz["name"] = biz.get("name") or name
                    biz["city"] = city
                    biz["country"] = country_name
                    biz["country_code"] = country_code
                    biz["category"] = query
                    biz["source"] = "google"
                    biz["maps_url"] = page.url
                    collected.add(biz["name"])
                    results.append(biz)

                    if len(results) >= max_results:
                        break

                    await page.go_back(wait_until="domcontentloaded")
                    await page.wait_for_timeout(1200)
                except Exception:
                    continue

            # Scroll the results panel
            results_panel = await page.query_selector("div[role='feed']")
            if results_panel:
                await results_panel.evaluate("el => el.scrollTop += 800")
            else:
                await page.evaluate("window.scrollBy(0,800)")
            await page.wait_for_timeout(1500)
            scroll_count += 1

        await browser.close()

    return results


async def _extract_google_details(page: Page) -> dict:
    data = {}
    try:
        # Name (h1 in sidebar)
        name_el = await page.query_selector("h1.DUwDvf, h1[data-attrid]")
        if name_el:
            data["name"] = (await name_el.inner_text()).strip()

        # Phone
        phone_els = await page.query_selector_all("[data-item-id^='phone:tel:'], [aria-label*='phone' i], button[data-tooltip*='phone' i]")
        for el in phone_els:
            aria = await el.get_attribute("aria-label") or ""
            data_id = await el.get_attribute("data-item-id") or ""
            raw = data_id.replace("phone:tel:", "") or aria
            phone = _clean_phone(raw)
            if phone:
                data["phone"] = phone
                break

        # Address
        addr_el = await page.query_selector("[data-item-id='address'], button[data-tooltip*='address' i]")
        if addr_el:
            data["address"] = (await addr_el.get_attribute("aria-label") or "").replace("Address: ", "").strip()

        # Website
        web_el = await page.query_selector("a[data-item-id='authority']")
        if web_el:
            data["website"] = await web_el.get_attribute("href") or ""

        # Rating
        rating_el = await page.query_selector("div.F7nice span[aria-hidden='true']")
        if rating_el:
            try:
                data["rating"] = float((await rating_el.inner_text()).replace(",", "."))
            except Exception:
                pass

        # Reviews
        reviews_el = await page.query_selector("div.F7nice span[aria-label*='review' i]")
        if reviews_el:
            aria = await reviews_el.get_attribute("aria-label") or ""
            nums = re.findall(r"[\d,]+", aria)
            if nums:
                data["reviews_count"] = int(nums[0].replace(",", ""))

    except Exception:
        pass

    return data


async def _scrape_via_api(
    query: str,
    city: str,
    country_code: str,
    country_name: str,
    max_results: int,
) -> list[dict]:
    """Use Google Places API when key is available."""
    results = []
    async with httpx.AsyncClient() as client:
        # Text search
        resp = await client.get(
            "https://maps.googleapis.com/maps/api/place/textsearch/json",
            params={
                "query": f"{query} in {city}",
                "key": GOOGLE_MAPS_API_KEY,
                "region": country_code,
            },
            timeout=15,
        )
        data = resp.json()
        places = data.get("results", [])

        for place in places[:max_results]:
            pid = place.get("place_id", "")
            # Get details
            details_resp = await client.get(
                "https://maps.googleapis.com/maps/api/place/details/json",
                params={
                    "place_id": pid,
                    "fields": "name,formatted_phone_number,formatted_address,website,rating,user_ratings_total,url",
                    "key": GOOGLE_MAPS_API_KEY,
                },
                timeout=15,
            )
            d = details_resp.json().get("result", {})
            results.append({
                "name": d.get("name", ""),
                "phone": _clean_phone(d.get("formatted_phone_number", "")),
                "address": d.get("formatted_address", ""),
                "website": d.get("website", ""),
                "rating": d.get("rating"),
                "reviews_count": d.get("user_ratings_total"),
                "maps_url": d.get("url", ""),
                "city": city,
                "country": country_name,
                "country_code": country_code,
                "category": query,
                "source": "google_api",
            })

    return results


def scrape_google_sync(
    query: str,
    city: str,
    country_code: str,
    country_name: str,
    max_results: int = 50,
) -> list[dict]:
    return asyncio.run(scrape_google_maps(query, city, country_code, country_name, max_results))
