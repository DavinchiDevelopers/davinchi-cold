import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api import leads, search, messages, stats, niches, receptionist

from db.database import init_db
init_db()

app = FastAPI(title="Davinchi Cold API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stats.router, prefix="/api")
app.include_router(leads.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(messages.router, prefix="/api")
app.include_router(niches.router, prefix="/api")
app.include_router(receptionist.router, prefix="/api")
