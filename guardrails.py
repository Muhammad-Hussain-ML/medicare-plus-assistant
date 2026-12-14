"""Rule-based guardrails: block medical advice and off-topic questions before the LLM is called."""

# Questions asking for clinical advice are always refused.
MEDICAL_KEYWORDS = [
    "diagnosis", "diagnose", "prescribe", "prescription", "medication", "dosage",
    "treatment", "symptoms", "disease", "cure", "medicine", "drug",
    "tablet", "injection", "surgery recommendation",
]

# Anything about the hospital itself (services, doctors, bookings) is allowed.
HOSPITAL_KEYWORDS = [
    "doctor", "appointment", "hospital", "medicare", "department",
    "insurance", "otp", "booking", "schedule", "timing", "hours",
    "cardiolog", "neurolog", "orthopedic", "gynecolog", "pediatric",
    "oncolog", "radiolog", "physician", "lab", "report", "ward",
    "emergency", "admission", "discharge", "fee", "charges", "visit",
    "patient", "staff", "clinic", "facility", "service", "floor",
    "dr.", "dr ", "raza", "khan", "ali", "fatima", "usman", "sara",
    "language", "record", "result", "home", "sample",
    "hi", "hello", "help", "what", "how", "when", "where", "who", "does", "is", "can",
]

OUT_OF_SCOPE_RESPONSE = (
    "I'm sorry, I'm only able to answer questions about MediCare Plus Hospital. "
    "Please contact our staff directly for further assistance."
)
MEDICAL_ADVICE_RESPONSE = (
    "I'm not able to provide medical advice, diagnosis, or prescriptions. "
    "Please consult a qualified doctor at MediCare Plus Hospital."
)


def check_guardrails(query: str) -> dict:
    """Return {"blocked": bool, "response": str | None} for a user query."""
    query_lower = query.lower()

    if any(keyword in query_lower for keyword in MEDICAL_KEYWORDS):
        return {"blocked": True, "response": MEDICAL_ADVICE_RESPONSE}

    if any(keyword in query_lower for keyword in HOSPITAL_KEYWORDS):
        return {"blocked": False, "response": None}

    return {"blocked": True, "response": OUT_OF_SCOPE_RESPONSE}
