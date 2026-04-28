from pydantic import BaseModel

class AskRequest(BaseModel):
    query: str
    role: str = "student"  # default role if not provided

class AskResponse(BaseModel):
    answer: str
