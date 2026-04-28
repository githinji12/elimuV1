from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from app.routes import ask, whatsapp, ussd
from app import status
from app.services.cleanup_service import cleanup_sessions  # <-- your cleanup function

app = FastAPI(
    title="Elimu AI",
    version="1.0.0",
    description="An API for Elimu AI tutoring via Ask, WhatsApp, and USSD routes."
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(ask.router, prefix="/ask", tags=["Ask"])
app.include_router(whatsapp.router, tags=["WhatsApp"])   # stays at /whatsapp
app.include_router(ussd.router, tags=["USSD"])
app.include_router(status.router, tags=["Status"])

# Root
@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Welcome to Elimu AI API",
        "routes": ["/ask", "/whatsapp", "/ussd", "/status"],
        "docs": "/docs",
        "version": "1.0.0"
    }

# APScheduler setup
scheduler = BackgroundScheduler()

@app.on_event("startup")
async def startup_event():
    print("Starting Elimu AI API...")
    # Run cleanup every 5 minutes
    scheduler.add_job(cleanup_sessions, "interval", minutes=5)
    scheduler.start()

@app.on_event("shutdown")
async def shutdown_event():
    print("Shutting down Elimu AI API...")
    scheduler.shutdown()
