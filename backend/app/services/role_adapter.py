"""
role_adapter.py
Utility functions to adapt Elimu AI answers based on user role and language.
"""

def adapt_answer(base_answer: str, role: str = "student", language: str = "english") -> str:
    """
    Wrap the AI's base answer with role- and language-specific formatting.

    Args:
        base_answer (str): The raw answer from the RAG pipeline or AI model.
        role (str): The role context ("student", "teacher", "parent").
        language (str): The language context ("english", "kiswahili").

    Returns:
        str: A role- and language-adapted answer string.
    """
    role = (role or "student").lower()
    language = (language or "english").lower()

    if language == "kiswahili":
        if role == "student":
            return f"📘 Rafiki wa Mwanafunzi:\n\n{base_answer}"
        elif role == "teacher":
            return f"🧑‍🏫 Mwongozo wa Mwalimu:\n\n{base_answer}"
        elif role == "parent":
            return f"📙 Ushauri kwa Mzazi:\n\n{base_answer}"
        else:
            return base_answer
    else:  # English
        if role == "student":
            return f"📘 Student-friendly:\n\n{base_answer}"
        elif role == "teacher":
            return f"🧑‍🏫 Teacher Guidance:\n\n{base_answer}"
        elif role == "parent":
            return f"📙 Parent advice:\n\n{base_answer}"
        else:
            return base_answer


def is_valid_role(role: str) -> bool:
    """
    Check if the provided role is one of the supported roles.

    Args:
        role (str): Role string to validate.

    Returns:
        bool: True if valid, False otherwise.
    """
    return role.lower() in ["student", "teacher", "parent"]
