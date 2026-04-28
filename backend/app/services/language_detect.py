import langdetect

def detect_language(text: str) -> str:
    try:
        lang = langdetect.detect(text)
        if lang == "sw":
            return "kiswahili"
        else:
            return "english"
    except:
        return "english"
