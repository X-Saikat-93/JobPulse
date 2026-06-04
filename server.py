"""
Lightweight web server for scheduled deployment (Render / Fly.io / Railway).
Exposes /send endpoint so cron-job.org can trigger daily email batches.

Usage:
  pip install fastapi uvicorn
  uvicorn server:app --host 0.0.0.0 --port 8000

  Then set cron-job.org to call: https://your-app.com/send?token=your-secret
"""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Query, HTTPException

from config import Config
from csv_reader import load_contacts
from email_sender import send_batch
from resume_reader import extract_resume_text

CRON_TOKEN = os.getenv("CRON_TOKEN", "change-me-in-production")


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Server started")
    yield
    print("Server stopped")


app = FastAPI(title="HR Email Automation", lifespan=lifespan)


@app.get("/")
def health():
    return {"status": "ok", "message": "HR Email Automation server running"}


@app.get("/send")
def trigger_send(
    limit: int = Query(25, description="Emails to send this batch"),
    token: str = Query(..., description="Secret token for auth"),
):
    if token != CRON_TOKEN:
        raise HTTPException(status_code=403, detail="Invalid token")

    contacts = load_contacts(Config.CSV_PATH)
    resume_text = extract_resume_text(Config.RESUME_PDF_PATH)

    send_batch(
        contacts=contacts,
        resume_text=resume_text,
        dry_run=False,
        limit=limit,
        start_index=0,
    )

    return {"status": "completed", "limit": limit}
