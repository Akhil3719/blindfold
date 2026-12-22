"""
Blindfold backend -- FastAPI app.

Run with:
    uvicorn main:app --reload --port 8000

Architecture reminder (see README.md for the full diagram):
  Frontend detects + redacts PII locally (real, in-browser JS -- see
  frontend/app.js). Only typed placeholders ever reach this server.
  This server's job is the "cloud planner" step only.
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from routes import health, planner, sessions

app = FastAPI(
    title="Blindfold Privacy Firewall",
    description="On-device Visual Perception & Privacy Firewall for Light-weight Browser Agents",
    version="1.0.0",
)

# Dev-friendly CORS: allows direct API access if opened from elsewhere
cors_origins = os.environ.get("CORS_ORIGINS", "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if cors_origins == "*" else cors_origins.split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(planner.router)
app.include_router(sessions.router)

# Mount frontend static directory so visiting http://localhost:8000/ loads the website directly
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

