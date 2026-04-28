from fastapi import APIRouter, Form
from fastapi.responses import PlainTextResponse
from typing import Dict, Any
from datetime import datetime, timedelta
from app.services.ai_service import get_ai_response
from app.services.role_adapter import adapt_answer
from app.services.supabase_service import get_user_session, save_user_session
import traceback

router = APIRouter()

ROLE_MAP: Dict[str, str] = {"1": "student", "2": "teacher", "3": "parent"}
LANG_MAP: Dict[str, str] = {"1": "english", "2": "kiswahili"}
SESSION_TIMEOUT = timedelta(minutes=5)


def paginate_answer(answer: str, page_size: int = 160) -> list[str]:
    return [answer[i:i+page_size] for i in range(0, len(answer), page_size)]


@router.post("/ussd")
async def ussd_webhook(
    sessionId: str = Form(...),
    serviceCode: str = Form(...),
    phoneNumber: str = Form(...),
    text: str = Form("")
):
    session: Dict[str, Any] = {}

    try:
        user_id: str = phoneNumber
        session = get_user_session(user_id) or {}

        # Ensure required keys exist
        session.setdefault("language", None)
        session.setdefault("role", None)
        session.setdefault("updated_at", None)
        session.setdefault("page_index", 0)

        # --- Session timeout check ---
        if isinstance(session.get("updated_at"), str):
            try:
                last_update = datetime.fromisoformat(session["updated_at"].replace("Z", "+00:00"))
                if datetime.utcnow() - last_update > SESSION_TIMEOUT:
                    return PlainTextResponse(
                        "END ⏰ Session expired. Please dial again to start a new session."
                        if session.get("language") == "english"
                        else "END ⏰ Kikao kimeisha muda wake. Tafadhali piga tena kuanza upya."
                    )
            except ValueError:
                pass

        inputs = text.split("*") if text else []
        step = len(inputs)

        # Step 1: Language selection
        if step == 1 and not session["language"]:
            choice = inputs[-1]
            if choice in LANG_MAP:
                session["language"] = LANG_MAP[choice]
                session["updated_at"] = datetime.utcnow().isoformat()
                save_user_session(user_id, session)
                return PlainTextResponse(
                    "CON Language set: English\nChoose role:\n1. Student\n2. Teacher\n3. Parent"
                    if session["language"] == "english"
                    else "CON Lugha imewekwa Kiswahili\nChagua jukumu:\n1. Mwanafunzi\n2. Mwalimu\n3. Mzazi"
                )
            return PlainTextResponse(
                "CON Invalid choice. Try again:\n1. English\n2. Kiswahili"
                if session.get("language") == "english"
                else "CON Chaguo batili. Jaribu tena:\n1. Kiingereza\n2. Kiswahili"
            )

        # Step 0: Language menu
        if step == 0 and not session["language"]:
            return PlainTextResponse("CON Karibu Elimu AI\nChagua lugha:\n1. English\n2. Kiswahili")

        # Step 2: Role selection
        if step == 2 and not session["role"]:
            choice = inputs[-1]
            if choice in ROLE_MAP:
                session["role"] = ROLE_MAP[choice]
                session["updated_at"] = datetime.utcnow().isoformat()
                save_user_session(user_id, session)
                return PlainTextResponse(
                    "CON Role set. Now type your question (or 0 to exit):"
                    if session["language"] == "english"
                    else "CON Jukumu limewekwa. Sasa andika swali lako (au 0 kuondoka):"
                )
            return PlainTextResponse(
                "CON Invalid choice. Try again:\n1. Student\n2. Teacher\n3. Parent"
                if session.get("language") == "english"
                else "CON Chaguo batili. Jaribu tena:\n1. Mwanafunzi\n2. Mwalimu\n3. Mzazi"
            )

        # Step 2 again: Role already set, prompt for question
        if step == 2 and session.get("role"):
            return PlainTextResponse(
                "CON Now type your question (or 0 to exit):"
                if session.get("language") == "english"
                else "CON Sasa andika swali lako (au 0 kuondoka):"
            )

        # Step 3+: Questions
        if step >= 3:
            query: str = inputs[-1].strip()

            # Exit option
            if query in ["0", "exit"]:
                return PlainTextResponse(
                    "END Thank you for using Elimu AI. Goodbye!"
                    if session.get("language") == "english"
                    else "END Asante kwa kutumia Elimu AI. Kwaheri!"
                )

            # Guard: if user hasn't asked a real question yet
            if not query or query.isdigit():
                return PlainTextResponse(
                    "CON Please type your question (or 0 to exit):"
                    if session.get("language") == "english"
                    else "CON Tafadhali andika swali lako (au 0 kuondoka):"
                )

            role: str = session.get("role") or "student"
            language: str = session.get("language") or "english"

            try:
                raw_answer: str = get_ai_response(query, role=role, language=language)
            except Exception:
                print("❌ AI ERROR:", traceback.format_exc())
                raw_answer = (
                    "Sorry, I couldn't process your request right now."
                    if language == "english"
                    else "Samahani, siwezi kushughulikia ombi lako kwa sasa."
                )

            try:
                role_answer: str = adapt_answer(base_answer=raw_answer, role=role, language=language)
            except Exception:
                print("❌ ADAPT ERROR:", traceback.format_exc())
                role_answer = raw_answer

            chunks = paginate_answer(role_answer, page_size=160)
            page_index: int = int(session.get("page_index") or 0)

            if query.isdigit() and int(query) > 0:
                page_index = int(query) - 1

            if page_index >= len(chunks):
                return PlainTextResponse(
                    "END End of answer. Type 0 to exit."
                    if language == "english"
                    else "END Mwisho wa jibu. Andika 0 kuondoka."
                )

            current_chunk = chunks[page_index]
            session["page_index"] = page_index
            session["updated_at"] = datetime.utcnow().isoformat()
            save_user_session(user_id, session)

            if page_index < len(chunks) - 1:
                menu = (
                    f"CON {current_chunk}\n\nReply with {page_index+2} for next page or 0 to exit."
                    if language == "english"
                    else f"CON {current_chunk}\n\nJibu kwa {page_index+2} kwa ukurasa unaofuata au 0 kuondoka."
                )
            else:
                menu = (
                    f"CON {current_chunk}\n\nEnd of answer. Type 0 to exit."
                    if language == "english"
                    else f"CON {current_chunk}\n\nMwisho wa jibu. Andika 0 kuondoka."
                )

            return PlainTextResponse(menu)

        # Fallback
        return PlainTextResponse(
            "CON Please continue by selecting an option."
            if session.get("language") == "english"
            else "CON Tafadhali endelea kwa kuchagua chaguo."
        )

    except Exception:
        print("🔥 FULL SYSTEM ERROR:", traceback.format_exc())
        lang = session.get("language") if session else "english"
        return PlainTextResponse(
            "END ⚠️ System error, please try again."
            if lang == "english"
            else "END ⚠️ Hitilafu ya mfumo, tafadhali jaribu tena."
        )
