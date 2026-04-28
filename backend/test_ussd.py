import requests

BASE_URL = "http://127.0.0.1:8000/ussd"  # Adjust if running on a different host/port

def send_ussd(session_id, phone_number, text):
    payload = {
        "sessionId": session_id,
        "serviceCode": "*123#",
        "phoneNumber": phone_number,
        "text": text
    }
    resp = requests.post(BASE_URL, data=payload)
    print(f"USSD Request (text='{text}') → Response:\n{resp.text}\n{'-'*60}")

def simulate_flow():
    session_id = "test123"
    phone_number = "+254745506462"

    # Step 0: Dial in (no text yet)
    send_ussd(session_id, phone_number, "")

    # Step 1: Choose language (English)
    send_ussd(session_id, phone_number, "1")

    # Step 2: Choose role (Student)
    send_ussd(session_id, phone_number, "1*1")

    # Step 3: Ask a question
    send_ussd(session_id, phone_number, "1*1*What is photosynthesis?")

    # Step 4: Paginate (next page of answer)
    send_ussd(session_id, phone_number, "1*1*2")

    # Step 5: Exit
    send_ussd(session_id, phone_number, "1*1*0")

if __name__ == "__main__":
    simulate_flow()
