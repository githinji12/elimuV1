from fastapi import APIRouter, Form
from fastapi.responses import Response
from twilio.twiml.messaging_response import MessagingResponse
import os
import requests

router = APIRouter()

SUPABASE_URL = os.getenv("SUPABASE_URL")  # e.g. https://xyzcompany.supabase.co
SUPABASE_KEY = os.getenv("SUPABASE_KEY")  # service role key

@router.post("/status")
async def status_webhook(
    MessageSid: str = Form(""),
    MessageStatus: str = Form(""),
    To: str = Form(""),
    From: str = Form("")
):
    print(f"📡 Status update: {MessageSid} → {MessageStatus}")

    # Build payload
    payload = {
        "message_sid": MessageSid,
        "status": MessageStatus,
        "to_number": To,
        "from_number": From
    }

    # Insert into Supabase via REST API
    try:
        resp = requests.post(
            f"{SUPABASE_URL}/rest/v1/message_status",
            headers={
                "apikey": SUPABASE_KEY,
                "Authorization": f"Bearer {SUPABASE_KEY}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal"
            },
            json=payload,
            timeout=5
        )
        if resp.status_code not in (200, 201):
            print("⚠️ Supabase insert failed:", resp.status_code, resp.text)
    except Exception as e:
        print("⚠️ Error logging to Supabase:", e)

    # Optionally send confirmation when message is read
    if MessageStatus == "read":
        twilio_resp = MessagingResponse()
        twilio_resp.message("🔵 Message confirmed as read by system.")
        return Response(content=str(twilio_resp), media_type="application/xml")

    return Response(content="OK", media_type="text/plain")
