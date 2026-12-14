from otp import generate_otp, send_otp_email, verify_otp, send_confirmation_email

booking_sessions = {}

AVAILABLE_DOCTORS = [
    "Dr. Ahmed Raza",
    "Dr. Sara Khan",
    "Dr. Ali Hassan",
    "Dr. Fatima Malik",
    "Dr. Usman Tariq",
    "Dr. Ayesha Siddiqui",
    "Dr. Omar Farooq",
    "Dr. Zara Ahmed"
]

def start_booking(session_id: str) -> str:
    booking_sessions[session_id] = {"step": "name"}
    return "Sure! Let's book your appointment. Please provide your full name."

def process_booking(session_id: str, user_input: str) -> dict:
    session = booking_sessions.get(session_id)

    if not session:
        return {"message": "No active booking session. Please start again.", "done": False}

    step = session["step"]

    if step == "name":
        session["name"] = user_input
        session["step"] = "doctor"
        doctors_list = "\n".join(AVAILABLE_DOCTORS)
        return {
            "message": f"Thank you {user_input}! Please choose a doctor:\n{doctors_list}",
            "done": False
        }

    elif step == "doctor":
        matched = next((d for d in AVAILABLE_DOCTORS if d.lower() in user_input.lower()), None)
        if not matched:
            return {
                "message": "Doctor not found. Please choose from the available doctors list.",
                "done": False
            }
        session["doctor"] = matched
        session["step"] = "date"
        return {
            "message": f"Great! You selected {matched}. Please provide your preferred date (e.g. 2026-05-20).",
            "done": False
        }

    elif step == "date":
        session["date"] = user_input
        session["step"] = "time"
        return {
            "message": "Please provide your preferred time (e.g. 10:00 AM).",
            "done": False
        }

    elif step == "time":
        session["time"] = user_input
        session["step"] = "email"
        return {
            "message": "Please provide your email address to receive the OTP.",
            "done": False
        }

    elif step == "email":
        email = user_input
        session["email"] = email
        session["step"] = "otp"

        otp = generate_otp(email)
        sent = send_otp_email(email, otp)

        if sent:
            return {
                "message": f"OTP sent to {email}. Please enter the OTP to confirm your appointment.",
                "done": False
            }
        else:
            return {
                "message": "Failed to send OTP. Please check your email and try again.",
                "done": False
            }
    elif step == "otp":
        email = session["email"]
        if verify_otp(email, user_input):
            name = session["name"]
            doctor = session["doctor"]
            date = session["date"]
            time = session["time"]
            del booking_sessions[session_id]
            send_confirmation_email(email, name, doctor, date, time)
            return {
                "message": f"Appointment confirmed!\n\nName: {name}\nDoctor: {doctor}\nDate: {date}\nTime: {time}\n\nA confirmation email has been sent to {email}.\n\nThank you for choosing MediCare Plus Hospital.",
                "done": True
            }
        else:
            return {
                "message": "Invalid OTP. Please try again.",
                "done": False
            }

    return {"message": "Something went wrong. Please start again.", "done": False}