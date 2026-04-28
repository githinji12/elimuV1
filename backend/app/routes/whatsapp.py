from fastapi import APIRouter, Form
from fastapi.responses import Response
from twilio.twiml.messaging_response import MessagingResponse
from app.services.ai_service import get_ai_response
from app.services.role_adapter import adapt_answer
from app.services.supabase_service import get_user_session, save_user_session
import traceback

router = APIRouter()

# Role mapping by number
ROLE_MAP = {
    "1": "student",
    "2": "teacher",
    "3": "parent"
}

# Language mapping by number
LANG_MAP = {
    "1": "english",
    "2": "kiswahili"
}

# Kiswahili role labels
ROLE_MAP_SW = {
    "student": "Mwanafunzi",
    "teacher": "Mwalimu",
    "parent": "Mzazi"
}


@router.post("/whatsapp")
async def whatsapp_webhook(Body: str = Form(""), From: str = Form("")):
    print("🔥 WEBHOOK HIT")

    resp = MessagingResponse()

    try:
        user_id = From or "unknown"
        message = (Body or "").strip()

        # Handle empty messages (images, stickers, etc.)
        if not message:
            resp.message("⚠️ Please send a text message.")
            return Response(content=str(resp), media_type="application/xml")

        # Load session safely
        session = get_user_session(user_id) or {}
        session.setdefault("language", None)
        session.setdefault("role", None)

        language = session.get("language")
        role = session.get("role")

        # FIRST TIME USER
        if not language and not role and not get_user_session(user_id):
            save_user_session(user_id, session)
            resp.message(
                "Welcome to Elimu AI 👋\n"
                "Please choose your language:\n"
                "1️⃣ English\n"
                "2️⃣ Kiswahili"
            )
            return Response(content=str(resp), media_type="application/xml")

        # LANGUAGE SELECTION
        if not language:
            if message in LANG_MAP:
                session["language"] = LANG_MAP[message]
                save_user_session(user_id, session)

                if session["language"] == "english":
                    resp.message(
                        "✅ Language set: English\n"
                        "Now choose your role:\n"
                        "1️⃣ Student\n"
                        "2️⃣ Teacher\n"
                        "3️⃣ Parent"
                    )
                else:
                    resp.message(
                        "✅ Lugha imewekwa Kiswahili\n"
                        "Sasa chagua jukumu lako:\n"
                        "1️⃣ Mwanafunzi\n"
                        "2️⃣ Mwalimu\n"
                        "3️⃣ Mzazi"
                    )
            else:
                resp.message(
                    "Please choose your language:\n"
                    "1️⃣ English\n"
                    "2️⃣ Kiswahili"
                )
            return Response(content=str(resp), media_type="application/xml")

        # ROLE SELECTION
        if not role:
            if message in ROLE_MAP:
                session["role"] = ROLE_MAP[message]
                save_user_session(user_id, session)

                if language == "english":
                    resp.message(
                        f"✅ Role set: {session['role'].capitalize()}\n"
                        "You can now ask your question."
                    )
                else:
                    resp.message(
                        f"✅ Jukumu limewekwa: {ROLE_MAP_SW[session['role']]}\n"
                        "Sasa unaweza kuuliza swali lako."
                    )
            else:
                if language == "english":
                    resp.message(
                        "Please choose your role:\n"
                        "1️⃣ Student\n"
                        "2️⃣ Teacher\n"
                        "3️⃣ Parent"
                    )
                else:
                    resp.message(
                        "Tafadhali chagua jukumu lako:\n"
                        "1️⃣ Mwanafunzi\n"
                        "2️⃣ Mwalimu\n"
                        "3️⃣ Mzazi"
                    )
            return Response(content=str(resp), media_type="application/xml")

        # AI PROCESSING (SAFE)
        try:
            raw_answer = get_ai_response(
                query=message,
                role=role,
                language=language
            )
        except Exception as ai_error:
            print("❌ AI ERROR:")
            print(traceback.format_exc())
            raw_answer = "Sorry, I couldn't process your request right now."

        # ROLE ADAPTATION (SAFE)
        try:
            role_answer = adapt_answer(
                base_answer=raw_answer,
                role=role,
                language=language
            )
        except Exception as adapt_error:
            print("❌ ADAPT ERROR:")
            print(traceback.format_exc())
            role_answer = raw_answer

        # Twilio message limit safeguard
        resp.message((role_answer or "No response generated.")[:1500])

    except Exception:
        print("🔥 FULL SYSTEM ERROR:")
        print(traceback.format_exc())
        resp.message("⚠️ System error, please try again.")

    return Response(content=str(resp), media_type="application/xml")