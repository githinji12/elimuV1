from fastapi import APIRouter
from app.schemas import AskRequest, AskResponse
from app.services.ai_service import get_ai_response
from app.services.role_adapter import adapt_answer

router = APIRouter(prefix="/ask", tags=["Ask"])

@router.post("/", response_model=AskResponse)
def ask_question(request: AskRequest):
    # Get raw AI answer (no role formatting)
    raw_answer = get_ai_response(request.query)

    # Apply role-specific formatting
    role_answer = adapt_answer(raw_answer, role=request.role)

    return AskResponse(answer=role_answer)
