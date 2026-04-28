import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
    AFRICASTALKING_API_KEY = os.getenv("AFRICASTALKING_API_KEY")
    DATABASE_URL = os.getenv("DATABASE_URL")

settings = Settings()
