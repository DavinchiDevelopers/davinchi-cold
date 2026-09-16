from fastapi import APIRouter
from db.database import get_stats

router = APIRouter()

@router.get("/stats")
def stats():
    return get_stats()
