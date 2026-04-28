"""
Initialize the routes package for Elimu AI.
This file ensures that FastAPI routers can be imported cleanly.
"""

# Explicitly import all route modules so they’re available via `app.routes`
from . import ask
from . import whatsapp
from . import ussd

# Optional: expose them in __all__ for cleaner imports
__all__ = ["ask", "whatsapp", "ussd"]
