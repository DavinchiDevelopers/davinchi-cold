import asyncio, uuid
from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel
from db.database import insert_lead
from config import COUNTRIES

router = APIRouter()
_jobs: dict[str, dict] = {}


class SearchRequest(BaseModel):
    query: str          # free-text OR empty if niche_key is set
    niche_key: str = "" # key from NICHE_CATEGORIES (used for OSM)
    country_code: str
    cities: list[str]
    source: str = "osm"   # osm | yandex | google | both
    max_results: int = 50


@router.get("/search/countries")
def get_countries():
    return COUNTRIES


@router.post("/search/run")
def run_search(body: SearchRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())[:8]
    _jobs[job_id] = {"status": "running", "found": 0, "log": []}
    background_tasks.add_task(_do_search, job_id, body)
    return {"job_id": job_id}


@router.get("/search/job/{job_id}")
def get_job(job_id: str):
    return _jobs.get(job_id, {"status": "not_found"})


async def _do_search(job_id: str, body: SearchRequest):
    job = _jobs[job_id]
    country_cfg = COUNTRIES.get(body.country_code, {})
    country_name = country_cfg.get("name", body.country_code)
    lang = "ru" if body.country_code in ("ru", "kz", "uz", "by") else "en"
    total = 0

    for city in body.cities:
        try:
            # ── OpenStreetMap (free, no key) ─────────────────────────────
            if body.source in ("osm", "both") and body.niche_key:
                from scraper.overpass import scrape_overpass
                results = await scrape_overpass(
                    niche_key=body.niche_key,
                    city=city,
                    country_code=body.country_code,
                    country_name=country_name,
                    max_results=body.max_results,
                )
                for r in results:
                    insert_lead(r)
                total += len(results)
                job["log"].append(f"OSM / {city}: {len(results)} leads")
                job["found"] = total

            # ── Yandex Maps (Playwright scraping) ────────────────────────
            ll = country_cfg.get("yandex_ll", {}).get(city, "")
            if body.source in ("yandex", "both") and ll and body.query:
                from scraper.yandex_maps import scrape_yandex
                results = await scrape_yandex(
                    query=body.query,
                    city=city,
                    ll=ll,
                    country_code=body.country_code,
                    country_name=country_name,
                    max_results=body.max_results,
                    lang=lang,
                )
                for r in results:
                    insert_lead(r)
                total += len(results)
                job["log"].append(f"Yandex / {city}: {len(results)} leads")
                job["found"] = total

            # ── Google Maps (Playwright scraping) ────────────────────────
            if body.source in ("google",) and body.query:
                from scraper.google_maps import scrape_google_maps
                results = await scrape_google_maps(
                    query=body.query,
                    city=city,
                    country_code=body.country_code,
                    country_name=country_name,
                    max_results=body.max_results,
                )
                for r in results:
                    insert_lead(r)
                total += len(results)
                job["log"].append(f"Google / {city}: {len(results)} leads")
                job["found"] = total

        except Exception as e:
            job["log"].append(f"Error ({city}): {str(e)[:120]}")

    job["status"] = "done"
    job["found"] = total
