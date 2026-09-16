from fastapi import APIRouter
from templates.messages import TEMPLATES, render, suggest_template

router = APIRouter()


@router.get("/templates")
def list_templates():
    return [
        {"key": k, "label": v["label"], "lang": v["lang"], "niche": v["niche"], "text": v["text"]}
        for k, v in TEMPLATES.items()
    ]


@router.post("/templates/render")
def render_template(body: dict):
    key = body.get("key", "")
    name = body.get("name", "")
    return {"text": render(key, name)}


@router.get("/templates/suggest")
def suggest(niche: str = "", country_code: str = ""):
    return {"key": suggest_template(niche, country_code)}
