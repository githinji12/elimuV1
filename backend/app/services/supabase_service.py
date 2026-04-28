import os
import requests
import traceback

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json"
}


def get_user_session(user_id: str):
    try:
        if not SUPABASE_URL or not SUPABASE_KEY:
            print("❌ Supabase env vars missing")
            return None

        resp = requests.get(
            f"{SUPABASE_URL}/rest/v1/user_sessions",
            headers=HEADERS,
            params={"user_id": f"eq.{user_id}"},
            timeout=5
        )

        if resp.status_code != 200:
            print(f"❌ Supabase GET failed: {resp.status_code} - {resp.text}")
            return None

        data = resp.json()

        if isinstance(data, list) and len(data) > 0:
            return data[0]

        return None

    except Exception:
        print("🔥 Supabase GET ERROR:")
        print(traceback.format_exc())
        return None


def save_user_session(user_id: str, session: dict):
    try:
        if not SUPABASE_URL or not SUPABASE_KEY:
            print("❌ Supabase env vars missing")
            return None

        payload = {
            "user_id": user_id,
            "language": session.get("language"),
            "role": session.get("role")
        }

        resp = requests.post(
            f"{SUPABASE_URL}/rest/v1/user_sessions?on_conflict=user_id",
            headers={
                "apikey": SUPABASE_KEY,
                "Authorization": f"Bearer {SUPABASE_KEY}",
                "Content-Type": "application/json",
                "Prefer": "resolution=merge-duplicates,return=representation"
            },
            json=payload,
            timeout=5
        )

        if resp.status_code not in [200, 201]:
            print(f"❌ Supabase SAVE failed: {resp.status_code} - {resp.text}")

        return resp.status_code

    except Exception:
        print("🔥 Supabase SAVE ERROR:")
        print(traceback.format_exc())
        return None