from fastapi import APIRouter, Query, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
import io, csv, asyncio

from db.database import (
    insert_lead, get_leads, update_lead_status,
    mark_message_sent, mark_replied, get_conn
)

router = APIRouter()


class LeadCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    country_code: Optional[str] = None
    category: Optional[str] = None
    address: Optional[str] = None
    website: Optional[str] = None
    notes: Optional[str] = None
    source: str = "manual"


class LeadUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    deal_status: Optional[str] = None
    telegram: Optional[str] = None
    email: Optional[str] = None


@router.get("/leads")
def list_leads(
    status: Optional[str] = Query(None),
    country_code: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    has_phone: Optional[bool] = Query(None),
    no_website: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(200),
    offset: int = Query(0),
):
    filters = {}
    if status:
        filters["status"] = status
    if country_code:
        filters["country_code"] = country_code
    if city:
        filters["city"] = city
    if category:
        filters["category"] = category
    if has_phone is not None:
        filters["has_phone"] = has_phone
    if no_website:
        filters["no_website"] = True

    leads = get_leads(filters)

    if search:
        s = search.lower()
        leads = [l for l in leads if
                 s in (l.get("name") or "").lower() or
                 s in (l.get("city") or "").lower() or
                 s in (l.get("phone") or "").lower()]

    total = len(leads)
    return {"total": total, "items": leads[offset: offset + limit]}


@router.post("/leads")
def create_lead(body: LeadCreate):
    lead_id = insert_lead(body.model_dump())
    return {"id": lead_id}


@router.patch("/leads/{lead_id}")
def update_lead(lead_id: int, body: LeadUpdate):
    conn = get_conn()
    c = conn.cursor()
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if not updates:
        return {"ok": True}
    sets = ", ".join(f"{k}=?" for k in updates)
    vals = list(updates.values()) + [lead_id]
    c.execute(f"UPDATE leads SET {sets}, updated_at=datetime('now') WHERE id=?", vals)
    conn.commit()
    conn.close()
    return {"ok": True}


@router.post("/leads/{lead_id}/sent")
def mark_sent(lead_id: int, body: dict):
    mark_message_sent(lead_id, body.get("message_text", ""), body.get("template_key", ""))
    return {"ok": True}


@router.post("/leads/{lead_id}/replied")
def mark_replied_route(lead_id: int):
    mark_replied(lead_id)
    return {"ok": True}


@router.post("/leads/{lead_id}/enrich")
async def enrich_lead_route(lead_id: int):
    from scraper.enricher import enrich_lead
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM leads WHERE id=?", (lead_id,))
    row = c.fetchone()
    conn.close()
    if not row:
        return {"error": "Lead not found"}

    data = await enrich_lead(
        row["name"], row["city"] or "", row["country"] or "",
        existing={k: row[k] for k in row.keys() if row[k]},
    )

    if data and not data.get("error"):
        conn = get_conn()
        c = conn.cursor()
        updatable = {k: v for k, v in data.items() if v}
        if updatable:
            sets = ", ".join(f"{k}=?" for k in updatable)
            vals = list(updatable.values()) + [lead_id]
            c.execute(
                f"UPDATE leads SET {sets}, updated_at=datetime('now') WHERE id=?", vals
            )
            conn.commit()
        conn.close()

    return {"ok": True, "found": data}


_enrich_jobs: dict[str, dict] = {}


@router.post("/leads/enrich-batch")
async def enrich_batch(background_tasks: BackgroundTasks):
    import uuid
    job_id = str(uuid.uuid4())[:8]
    _enrich_jobs[job_id] = {"status": "running", "done": 0, "total": 0, "errors": 0, "log": []}
    background_tasks.add_task(_run_batch_enrich, job_id)
    return {"job_id": job_id}


@router.get("/leads/enrich-batch/{job_id}")
def enrich_batch_status(job_id: str):
    return _enrich_jobs.get(job_id, {"status": "not_found"})


async def _run_batch_enrich(job_id: str):
    from scraper.enricher import enrich_lead
    job = _enrich_jobs[job_id]

    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT id, name, city, country FROM leads
        WHERE (website IS NULL OR website = '')
           OR (email IS NULL OR email = '')
           OR (instagram IS NULL OR instagram = '')
        ORDER BY created_at DESC
        LIMIT 100
    """)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()

    job["total"] = len(rows)

    for row in rows:
        try:
            data = await enrich_lead(row["name"], row["city"] or "", row["country"] or "")
            updatable = {k: v for k, v in data.items() if v and k != "error"}
            if updatable:
                conn = get_conn()
                c = conn.cursor()
                sets = ", ".join(f"{k}=?" for k in updatable)
                vals = list(updatable.values()) + [row["id"]]
                c.execute(f"UPDATE leads SET {sets}, updated_at=datetime('now') WHERE id=?", vals)
                conn.commit()
                conn.close()
                job["log"].append(f"{row['name']} → {', '.join(updatable.keys())}")
        except Exception:
            job["errors"] += 1
        job["done"] += 1
        await asyncio.sleep(1.5)  # be polite to DDG

    job["status"] = "done"


def _get_filtered_leads(
    status: Optional[str],
    country_code: Optional[str],
    category: Optional[str],
    has_phone: Optional[bool],
    no_website: Optional[bool],
    search: Optional[str],
) -> list[dict]:
    filters: dict = {}
    if status:
        filters["status"] = status
    if country_code:
        filters["country_code"] = country_code
    if category:
        filters["category"] = category
    if has_phone is not None:
        filters["has_phone"] = has_phone
    if no_website:
        filters["no_website"] = True

    leads = get_leads(filters)

    if search:
        s = search.lower()
        leads = [l for l in leads if
                 s in (l.get("name") or "").lower() or
                 s in (l.get("city") or "").lower() or
                 s in (l.get("phone") or "").lower()]
    return leads


EXPORT_FIELDS = ["id", "name", "category", "city", "country", "country_code",
                 "phone", "whatsapp", "telegram", "email", "instagram", "facebook",
                 "website", "address", "status", "deal_status", "notes",
                 "rating", "reviews_count", "source", "maps_url", "created_at"]


@router.get("/leads/export/csv")
def export_csv(
    status: Optional[str] = Query(None),
    country_code: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    has_phone: Optional[bool] = Query(None),
    no_website: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
):
    leads = _get_filtered_leads(status, country_code, category, has_phone, no_website, search)

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=EXPORT_FIELDS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(leads)

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue().encode("utf-8-sig")]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=leads_export.csv"},
    )


_DEJAVU = "/opt/homebrew/lib/python3.11/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf"
_DEJAVU_BOLD = "/opt/homebrew/lib/python3.11/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans-Bold.ttf"


@router.get("/leads/export/pdf")
def export_pdf(
    status: Optional[str] = Query(None),
    country_code: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    has_phone: Optional[bool] = Query(None),
    no_website: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
):
    from fpdf import FPDF
    from fpdf.enums import XPos, YPos

    leads = _get_filtered_leads(status, country_code, category, has_phone, no_website, search)

    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=10)
    pdf.add_font("DejaVu", "", _DEJAVU)
    pdf.add_font("DejaVu", "B", _DEJAVU_BOLD)
    pdf.add_page()

    pdf.set_font("DejaVu", "B", 13)
    pdf.cell(0, 8, f"Leads Export - {len(leads)} records",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("DejaVu", "", 8)
    active = [f for f in [
        f"status={status}" if status else None,
        f"country={country_code}" if country_code else None,
        f"niche={category}" if category else None,
        "has_phone" if has_phone else None,
        "no_website" if no_website else None,
        f'search="{search}"' if search else None,
    ] if f]
    pdf.cell(0, 5, "Filters: " + (", ".join(active) if active else "none"),
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)

    cols = [("Name", 60), ("City", 28), ("Phone", 32), ("Contacts", 22),
            ("Category", 28), ("Status", 20), ("Website", 57), ("Notes", 30)]

    pdf.set_fill_color(197, 241, 53)
    pdf.set_text_color(0)
    pdf.set_font("DejaVu", "B", 7)
    for col, w in cols:
        pdf.cell(w, 6, col, border=1, fill=True)
    pdf.ln()

    pdf.set_font("DejaVu", "", 7)
    fill = False
    for lead in leads:
        contacts = " | ".join(filter(None, [
            "Phone" if lead.get("phone") else None,
            "IG" if lead.get("instagram") else None,
            "WA" if lead.get("whatsapp") else None,
            "Email" if lead.get("email") else None,
            "TG" if lead.get("telegram") else None,
        ]))
        row_data = [
            (lead.get("name") or "")[:42],
            (lead.get("city") or "")[:18],
            (lead.get("phone") or "")[:18],
            contacts[:20],
            (lead.get("category") or "")[:18],
            (lead.get("status") or "")[:12],
            (lead.get("website") or "")[:40],
            (lead.get("notes") or "")[:24],
        ]
        if fill:
            pdf.set_fill_color(248, 248, 248)
        else:
            pdf.set_fill_color(255, 255, 255)
        for (_, w), text in zip(cols, row_data):
            pdf.cell(w, 5, text, border="B", fill=True)
        pdf.ln()
        fill = not fill

    buf = io.BytesIO(pdf.output())
    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=leads_export.pdf"},
    )
