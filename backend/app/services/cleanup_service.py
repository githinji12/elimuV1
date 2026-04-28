# app/services/cleanup_service.py
import requests, os
from datetime import datetime, timedelta

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

def cleanup_sessions():
    cutoff = (datetime.utcnow() - timedelta(minutes=5)).isoformat()
    resp = requests.delete(
        f"{SUPABASE_URL}/rest/v1/user_sessions",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json",
        },
        params={"updated_at": f"lt.{cutoff}"}
    )
    print("Cleanup status:", resp.status_code, resp.text)
