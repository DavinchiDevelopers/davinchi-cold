from fastapi import APIRouter
from config import NICHE_CATEGORIES

router = APIRouter()

@router.get("/niches")
def get_niches():
    return NICHE_CATEGORIES
