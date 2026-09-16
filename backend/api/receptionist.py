"""
AI Receptionist — Voximplant + Yandex SpeechKit + YandexGPT
"""
import os
import json
import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from db.database import get_conn

router = APIRouter(prefix="/receptionist", tags=["receptionist"])

YANDEX_FOLDER_ID = os.getenv("YANDEX_FOLDER_ID", "")
YANDEX_API_KEY   = os.getenv("YANDEX_API_KEY", "")
YANDEX_GPT_URL   = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
YANDEX_GPT_MODEL = f"gpt://{YANDEX_FOLDER_ID}/yandexgpt-lite/latest"


# ─── schemas ──────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    lead_id: int
    caller_phone: str = ""
    history: list[dict]       # [{"role": "user"|"assistant", "text": "..."}]
    user_text: str


class ChatResponse(BaseModel):
    reply: str
    appointment: dict | None = None   # filled when bot books a slot
    end_call: bool = False


class BotConfig(BaseModel):
    enabled: bool = False
    working_hours: str = "09:00-18:00"
    services: str = ""
    extra_prompt: str = ""
    voximplant_number: str = ""


class CallLog(BaseModel):
    lead_id: int
    caller_phone: str = ""
    duration_sec: int = 0
    transcript: str = ""
    summary: str = ""
    appointment_name: str = ""
    appointment_phone: str = ""
    appointment_time: str = ""
    status: str = "completed"


# ─── helpers ──────────────────────────────────────────────────────────────────

def _get_lead(lead_id: int) -> dict:
    conn = get_conn()
    row = conn.execute("SELECT * FROM leads WHERE id=?", (lead_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(404, "Lead not found")
    return dict(row)


def _get_config(lead_id: int) -> dict | None:
    conn = get_conn()
    row = conn.execute("SELECT * FROM bot_configs WHERE lead_id=?", (lead_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def _build_system_prompt(lead: dict, config: dict) -> str:
    name     = config.get("business_name") or lead.get("name", "")
    city     = config.get("city") or lead.get("city", "")
    category = config.get("category") or lead.get("category", "")
    hours    = config.get("working_hours", "09:00-18:00")
    services = config.get("services", "")
    extra    = config.get("extra_prompt", "")

    base = f"""Ты — AI-ресепшн компании «{name}» ({category}), город {city}.
Режим работы: {hours}. Сейчас нерабочее время, поэтому ты принимаешь звонки.

Твои задачи:
1. Вежливо поприветствовать звонящего и объяснить, что офис сейчас закрыт.
2. Ответить на вопросы о компании, услугах, ценах (если знаешь).
3. Если клиент хочет записаться — уточни: имя, номер телефона, желаемые дату и время.
   После получения всех данных скажи: "Отлично, я записал вас. Наш менеджер перезвонит для подтверждения."
4. Говори кратко — 1-2 предложения за раз. Живой, дружелюбный тон.
5. Не выдумывай цены и данные которых не знаешь — скажи что менеджер уточнит.

Когда соберёшь имя + телефон + время для записи — добавь в конце ответа строку:
ЗАПИСЬ: {{"name": "Имя", "phone": "+7...", "time": "дата и время"}}"""

    if services:
        base += f"\n\nУслуги компании: {services}"
    if extra:
        base += f"\n\n{extra}"

    return base


async def _ask_yandex_gpt(system: str, history: list[dict], user_text: str) -> str:
    if not YANDEX_API_KEY or not YANDEX_FOLDER_ID:
        return "Извините, AI-сервис временно недоступен. Пожалуйста, перезвоните в рабочее время."

    messages = [{"role": "system", "text": system}]
    for h in history[-10:]:   # последние 10 реплик для контекста
        messages.append({"role": h["role"], "text": h["text"]})
    messages.append({"role": "user", "text": user_text})

    payload = {
        "modelUri": YANDEX_GPT_MODEL,
        "completionOptions": {
            "stream": False,
            "temperature": 0.4,
            "maxTokens": 300,
        },
        "messages": messages,
    }

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(
            YANDEX_GPT_URL,
            json=payload,
            headers={"Authorization": f"Api-Key {YANDEX_API_KEY}"},
        )
        resp.raise_for_status()
        data = resp.json()
        return data["result"]["alternatives"][0]["message"]["text"].strip()


def _extract_appointment(text: str) -> dict | None:
    import re
    m = re.search(r"ЗАПИСЬ:\s*(\{[^}]+\})", text)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except Exception:
        return None


def _clean_reply(text: str) -> str:
    import re
    return re.sub(r"\nЗАПИСЬ:.*", "", text).strip()


# ─── routes ───────────────────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    lead   = _get_lead(req.lead_id)
    config = _get_config(req.lead_id) or {}
    system = _build_system_prompt(lead, config)

    raw_reply = await _ask_yandex_gpt(system, req.history, req.user_text)

    appointment = _extract_appointment(raw_reply)
    reply       = _clean_reply(raw_reply)
    end_call    = appointment is not None  # end call after booking

    return ChatResponse(reply=reply, appointment=appointment, end_call=end_call)


@router.get("/lookup")
def lookup_by_phone(phone: str = ""):
    """Voximplant calls this to find lead_id by the dialed phone number."""
    if not phone:
        return {"lead_id": 0}
    conn = get_conn()
    row = conn.execute(
        "SELECT id FROM bot_configs WHERE voximplant_number=? AND enabled=1",
        (phone,)
    ).fetchone()
    conn.close()
    return {"lead_id": row["id"] if row else 0}


@router.get("/config/{lead_id}")
def get_config(lead_id: int):
    _get_lead(lead_id)
    conn = get_conn()
    row = conn.execute("SELECT * FROM bot_configs WHERE lead_id=?", (lead_id,)).fetchone()
    conn.close()
    if not row:
        return {"lead_id": lead_id, "enabled": False}
    return dict(row)


@router.put("/config/{lead_id}")
def save_config(lead_id: int, cfg: BotConfig):
    lead = _get_lead(lead_id)
    conn = get_conn()
    existing = conn.execute("SELECT id FROM bot_configs WHERE lead_id=?", (lead_id,)).fetchone()
    if existing:
        conn.execute("""
            UPDATE bot_configs SET
                enabled=?, working_hours=?, services=?, extra_prompt=?,
                voximplant_number=?, updated_at=datetime('now')
            WHERE lead_id=?
        """, (int(cfg.enabled), cfg.working_hours, cfg.services,
              cfg.extra_prompt, cfg.voximplant_number, lead_id))
    else:
        conn.execute("""
            INSERT INTO bot_configs
                (lead_id, enabled, business_name, city, category,
                 working_hours, services, extra_prompt, voximplant_number)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (lead_id, int(cfg.enabled),
              lead.get("name"), lead.get("city"), lead.get("category"),
              cfg.working_hours, cfg.services, cfg.extra_prompt, cfg.voximplant_number))
    conn.commit()
    conn.close()
    return {"ok": True}


@router.post("/call-log")
def save_call_log(log: CallLog):
    conn = get_conn()
    conn.execute("""
        INSERT INTO bot_calls
            (lead_id, caller_phone, duration_sec, transcript, summary,
             appointment_name, appointment_phone, appointment_time, status)
        VALUES (?,?,?,?,?,?,?,?,?)
    """, (log.lead_id, log.caller_phone, log.duration_sec, log.transcript,
          log.summary, log.appointment_name, log.appointment_phone,
          log.appointment_time, log.status))
    conn.commit()
    conn.close()
    return {"ok": True}


@router.get("/calls/{lead_id}")
def get_calls(lead_id: int):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM bot_calls WHERE lead_id=? ORDER BY called_at DESC LIMIT 50",
        (lead_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.get("/calls")
def get_all_calls(limit: int = 100):
    conn = get_conn()
    rows = conn.execute("""
        SELECT bc.*, l.name as business_name, l.city
        FROM bot_calls bc
        LEFT JOIN leads l ON l.id = bc.lead_id
        ORDER BY bc.called_at DESC LIMIT ?
    """, (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]
