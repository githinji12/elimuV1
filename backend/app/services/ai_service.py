import os
import requests
from app.rag import rag_answer

# =========================
# CONFIG
# =========================
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Correct Groq OpenAI-compatible endpoint
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

MODEL_NAME = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")


# =========================
# MAIN AI FUNCTION
# =========================
def get_ai_response(query: str, role: str = "student", language: str = "english") -> str:
    """
    Get raw AI response using Groq API or fallback RAG pipeline.
    Role-specific formatting is handled separately in role_adapter.py.
    Language can be 'english' or 'kiswahili'.
    """

    role = (role or "student").lower().strip()
    language = (language or "english").lower().strip()

    # -------------------------
    # 1. Validate API Key
    # -------------------------
    if not GROQ_API_KEY:
        print("⚠️ Missing GROQ_API_KEY")
        return rag_answer(query)

    # -------------------------
    # 2. Build Prompt
    # -------------------------
    if language == "kiswahili":
        system_prompt = (
            f"Unaitwa Elimu AI, msaidizi wa kielimu kwa {role}. "
            "Toa majibu kwa Kiswahili, kwa njia rahisi na yenye muktadha, "
            "yanayofaa kwa wanafunzi, walimu au wazazi."
        )
    else:
        system_prompt = (
            f"You are Elimu AI, a helpful tutoring assistant for a {role}. "
            "Provide clear, contextual answers in English, suitable for students, teachers, or parents."
        )

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ],
        "temperature": 0.7
    }

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    # -------------------------
    # 3. Call Groq safely
    # -------------------------
    try:
        response = requests.post(
            GROQ_URL,
            json=payload,
            headers=headers,
            timeout=10
        )

        if response.status_code != 200:
            print("❌ Groq HTTP Error:", response.status_code, response.text)
            raise Exception("Groq API failed")

        data = response.json()

        base_answer = (
            data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
        )

        if not base_answer:
            raise Exception("Empty response from Groq")

    except Exception as e:
        print("⚠️ Groq failed, using RAG fallback:", str(e))
        base_answer = rag_answer(query)

    # -------------------------
    # 4. Safety trim for Twilio
    # -------------------------
    return base_answer.strip()[:1500]
