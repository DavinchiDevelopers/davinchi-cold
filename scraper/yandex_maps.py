"""
Scraper for Yandex Maps using Playwright.
Searches businesses by query + city, extracts name, phone, address, website.
"""
import asyncio
import json
import re
import time
from typing import Iterator
from playwright.async_api import async_playwright, Page, BrowserContext
from tenacity import retry, stop_after_attempt, wait_exponential


YANDEX_SEARCH_URL = "https://yandex.ru/maps/?text={query}&ll={ll}&z=12"
YANDEX_SEARCH_URL_EN = "https://yandex.com/maps/?text={query}&ll={ll}&z=12"


def _clean_phone(raw: str) -> str:
    if not raw:
        return ""
    digits = re.sub(r"[^\d+]", "", raw)
    return digits if len(digits) >= 7 else ""


async def scrape_yandex(
    query: str,
    city: str,
    ll: str,
    country_code: str,
    country_name: str,
    max_results: int = 50,
    lang: str = "ru",
) -> list[dict]:
    results = []
    base_url = YANDEX_SEARCH_URL if lang == "ru" else YANDEX_SEARCH_URL_EN
    search_url = base_url.format(query=query.replace(" ", "+"), ll=ll)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"]
        )
        ctx = await browser.new_context(
            viewport={"width": 1280, "height": 900},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            locale="ru-RU" if lang == "ru" else "en-US",
        )
        page = await ctx.new_page()

        await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(3000)

        # Scroll through the results list to load more
        collected = set()
        scroll_attempts = 0
        max_scrolls = max(10, max_results // 5)

        while len(results) < max_results and scroll_attempts < max_scrolls:
            # Find all business cards in sidebar
            cards = await page.query_selector_all(".search-snippet-view")
            if not cards:
                cards = await page.query_selector_all("[class*='search-snippet']")
            if not cards:
                cards = await page.query_selector_all("[class*='ListItem']")

            for card in cards:
                try:
                    # Extract name
                    name_el = await card.query_selector("[class*='title']")
                    if not name_el:
                        name_el = await card.query_selector("h2, h3, [class*='name']")
                    name = (await name_el.inner_text()).strip() if name_el else ""

                    if not name or name in collected:
                        continue

                    # Click card to get details
                    await card.click()
                    await page.wait_for_timeout(1500)

                    biz = await _extract_business_details(page)
                    if biz.get("name") or name:
                        biz["name"] = biz.get("name") or name
                        biz["city"] = city
                        biz["country"] = country_name
                        biz["country_code"] = country_code
                        biz["category"] = query
                        biz["source"] = "yandex"
                        biz["maps_url"] = page.url
                        collected.add(biz["name"])
                        results.append(biz)

                    if len(results) >= max_results:
                        break
                except Exception:
                    continue

            # Scroll the sidebar list
            sidebar = await page.query_selector("[class*='scroll__container']")
            if sidebar:
                await sidebar.evaluate("el => el.scrollTop += 600")
            else:
                await page.evaluate("window.scrollBy(0, 600)")

            await page.wait_for_timeout(1500)
            scroll_attempts += 1

        await browser.close()

    return results


async def _extract_business_details(page: Page) -> dict:
    data = {}
    try:
        # Name
        name_sel = "h1[class*='title'], [class*='card-title'], [class*='orgpage-header']"
        name_el = await page.query_selector(name_sel)
        if name_el:
            data["name"] = (await name_el.inner_text()).strip()

        # Phone
        phone_els = await page.query_selector_all("[class*='phone'] a, [href^='tel:']")
        phones = []
        for el in phone_els:
            href = await el.get_attribute("href") or ""
            text = (await el.inner_text()).strip()
            phone = _clean_phone(href.replace("tel:", "") or text)
            if phone:
                phones.append(phone)
        data["phone"] = phones[0] if phones else ""

        # Address
        addr_el = await page.query_selector("[class*='address'] span, [class*='Address']")
        if addr_el:
            data["address"] = (await addr_el.inner_text()).strip()

        # Website
        web_el = await page.query_selector("[class*='links'] a[href*='http'], [class*='site'] a")
        if web_el:
            data["website"] = await web_el.get_attribute("href") or ""

        # Rating
        rating_el = await page.query_selector("[class*='rating__value'], [class*='Rating']")
        if rating_el:
            rating_text = (await rating_el.inner_text()).strip()
            try:
                data["rating"] = float(rating_text.replace(",", "."))
            except Exception:
                pass

        # Reviews count
        reviews_el = await page.query_selector("[class*='rating__count'], [class*='reviews-count']")
        if reviews_el:
            reviews_text = (await reviews_el.inner_text()).strip()
            nums = re.findall(r"\d+", reviews_text)
            if nums:
                data["reviews_count"] = int(nums[0])

    except Exception:
        pass

    return data


# Sync wrapper for Streamlit
def scrape_yandex_sync(
    query: str,
    city: str,
    ll: str,
    country_code: str,
    country_name: str,
    max_results: int = 50,
    lang: str = "ru",
) -> list[dict]:
    return asyncio.run(scrape_yandex(query, city, ll, country_code, country_name, max_results, lang))
