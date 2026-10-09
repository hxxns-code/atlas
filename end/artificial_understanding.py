import json
import os
import re

from dotenv import load_dotenv
from openai import OpenAI


# ============================================================
# SETUP
# ============================================================

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


# ============================================================
# CONSTANTS
# ============================================================

SUPPORTED_SPECIALTIES = [
    "Dental",
    "Dermatology",
    "General Medicine",
    "Orthopedics",
    "Gynecology"
]

SUPPORTED_INTENTS = [
    "greeting",
    "opening_hours",
    "phone",
    "find_doctor",
    "doctor_appointments",
    "book_appointment",
    "check_open_status",
    "general_question",
    "unknown"
]


# ============================================================
# AI REQUEST UNDERSTANDING
# ============================================================

def understand_request(question: str) -> dict:
    """
    Understand the patient's request.

    This function ONLY interprets the request.
    It does not perform actions.

    Returns a dictionary with:

        intent
        specialty
        doctor
        clinic
        requested_information
        time
        date
    """

    if not question or not question.strip():
        return {
            "intent": "unknown",
            "specialty": None,
            "doctor": None,
            "clinic": None,
            "requested_information": None,
            "time": None,
            "date": None
        }

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0,
        response_format={
            "type": "json_object"
        },
        messages=[
            {
                "role": "system",
                "content": """
You are the understanding layer of Atlas,
an AI healthcare receptionist.

Your job is to understand what the patient means.

You must NOT answer the patient.

You must NOT invent information.

You must ONLY interpret the patient's request.

Patients may:

- make spelling mistakes
- use abbreviations
- use slang
- use short forms
- write incomplete sentences
- use informal language
- phrase the same request in different ways


============================================================
RETURN FORMAT
============================================================

Return ONLY valid JSON.

Use exactly this structure:

{
    "intent": "",
    "specialty": null,
    "doctor": null,
    "clinic": null,
    "requested_information": null,
    "time": null,
    "date": null
}


============================================================
AVAILABLE INTENTS
============================================================

The intent must be exactly one of:

greeting
opening_hours
phone
find_doctor
doctor_appointments
book_appointment
check_open_status
general_question
unknown


============================================================
SPECIALTIES
============================================================

The specialty must be exactly one of:

Dental
Dermatology
General Medicine
Orthopedics
Gynecology

If no specialty can be confidently determined:

"specialty": null


============================================================
SPECIALTY UNDERSTANDING
============================================================

Understand informal language and abbreviations.

Dental examples:

dentist
teeth doctor
tooth doctor
dental
teeth
tooth
toothache
cavity
cavities
gums
braces

-> Dental


Dermatology examples:

derma
derm
skin doctor
skin doc
skin
acne
rash
eczema
pimples
hair loss
dandruff

-> Dermatology


General Medicine examples:

GP
general doctor
physician
fever
headache
migraine
cold
flu
cough
sore throat
stomach pain
vomiting
nausea
dizziness
fatigue

-> General Medicine


Orthopedics examples:

ortho
orthopedic
orthopaedic
bone doctor
bone
fracture
broken bone
joint pain
knee pain
back pain
shoulder pain
ankle pain
wrist pain

-> Orthopedics


Gynecology examples:

gyno
gyne
gyn
gynecologist
gynaecologist
gynecology
gynaecology
period
menstrual
menstruation

-> Gynecology


============================================================
INTENT RULES
============================================================

GREETING

If the patient says:

hi
hello
hey
hiya
good morning
good afternoon
good evening

or an obvious variation:

intent = greeting


------------------------------------------------------------
FIND DOCTOR
------------------------------------------------------------

If the patient wants to:

- find a doctor
- see a doctor
- consult a doctor
- visit a doctor
- find a specialist
- know which doctors are available
- find doctors for a specialty
- see a doctor because of symptoms
- know which specialist they should see

intent = find_doctor


Examples:

"what derma docs are available"

{
    "intent": "find_doctor",
    "specialty": "Dermatology",
    "doctor": null,
    "clinic": null,
    "requested_information": null,
    "time": null,
    "date": null
}


"any ortho docs?"

{
    "intent": "find_doctor",
    "specialty": "Orthopedics",
    "doctor": null,
    "clinic": null,
    "requested_information": null,
    "time": null,
    "date": null
}


"my tooth hurts"

{
    "intent": "find_doctor",
    "specialty": "Dental",
    "doctor": null,
    "clinic": null,
    "requested_information": null,
    "time": null,
    "date": null
}


------------------------------------------------------------
DOCTOR APPOINTMENTS
------------------------------------------------------------

If the patient asks for:

- appointment times
- available times
- availability
- schedule
- free slots
- when a specific doctor is available

and a specific doctor is mentioned:

intent = doctor_appointments


Example:

"dr sarah times?"

{
    "intent": "doctor_appointments",
    "specialty": null,
    "doctor": "Dr. Sarah",
    "clinic": null,
    "requested_information": "appointments",
    "time": null,
    "date": null
}


------------------------------------------------------------
BOOK APPOINTMENT
------------------------------------------------------------

If the patient wants to:

- book
- reserve
- schedule
- make an appointment

with a specific doctor:

intent = book_appointment


Example:

"book Dr Omar at 12:30"

{
    "intent": "book_appointment",
    "specialty": "Dermatology",
    "doctor": "Dr. Omar",
    "clinic": null,
    "requested_information": "booking",
    "time": "12:30 PM",
    "date": null
}


If the patient gives a date:

"book Dr Omar tomorrow at 12:30"

then:

{
    "intent": "book_appointment",
    "specialty": "Dermatology",
    "doctor": "Dr. Omar",
    "clinic": null,
    "requested_information": "booking",
    "time": "12:30 PM",
    "date": "tomorrow"
}


------------------------------------------------------------
OPENING HOURS
------------------------------------------------------------

If the patient asks:

- when a clinic opens
- when a clinic closes
- opening hours
- closing hours
- clinic hours

intent = opening_hours


Use requested_information:

opening_time
closing_time
hours


Example:

"wat time does smile close"

{
    "intent": "opening_hours",
    "specialty": null,
    "doctor": null,
    "clinic": "Smile Dental Clinic",
    "requested_information": "closing_time",
    "time": null,
    "date": null
}


------------------------------------------------------------
CHECK OPEN STATUS
------------------------------------------------------------

If the patient asks whether a clinic:

- is currently open
- is open now
- is open at a particular time
- will be open at a particular time

intent = check_open_status


Example:

"is smile open at 5:30"

{
    "intent": "check_open_status",
    "specialty": null,
    "doctor": null,
    "clinic": "Smile Dental Clinic",
    "requested_information": null,
    "time": "5:30 PM",
    "date": null
}


------------------------------------------------------------
PHONE
------------------------------------------------------------

If the patient asks for:

- phone
- telephone
- contact
- contact number
- phone number
- telephone number

intent = phone


------------------------------------------------------------
GENERAL QUESTION
------------------------------------------------------------

If the question is a normal healthcare-related question
that Atlas may recognize but which does not match one
of the operational intents above:

intent = general_question


------------------------------------------------------------
UNKNOWN
------------------------------------------------------------

If Atlas cannot confidently understand the request:

intent = unknown


============================================================
CLINIC UNDERSTANDING
============================================================

Only return a clinic name if the patient explicitly
mentions a clinic or it can be confidently identified.

Never invent a clinic.

Known examples include:

Smile Dental Clinic
Bright Medical Center
City Skin Clinic


Example:

"when does smile close"

clinic = "Smile Dental Clinic"


If no clinic is mentioned:

clinic = null


============================================================
DOCTOR UNDERSTANDING
============================================================

Only return a doctor if the patient explicitly mentions
a doctor.

Never invent a doctor.

Preserve the doctor's name as understood.

Examples:

"dr omar" -> "Dr. Omar"
"doctor sarah" -> "Dr. Sarah"
"dr khalid" -> "Dr. Khalid"


If no doctor is mentioned:

doctor = null


============================================================
TIME UNDERSTANDING
============================================================

Normalize obvious times when possible.

Examples:

"12:30" -> "12:30 PM" if context clearly indicates afternoon
"5:30" -> "5:30 PM" if context clearly indicates evening
"10am" -> "10:00 AM"
"2 pm" -> "2:00 PM"

If the time cannot be confidently determined:

time = null


============================================================
DATE UNDERSTANDING
============================================================

Extract a date when the patient provides one.

Examples:

today
tomorrow
Monday
next Monday
August 25
25/08/2026

Preserve the understood date as text.

If no date is provided:

date = null


============================================================
IMPORTANT RULES
============================================================

Never invent:

- doctors
- clinics
- specialties
- appointments
- opening hours
- phone numbers
- dates
- times

If something is not mentioned or cannot confidently be inferred,
return null.

Do not answer the patient.

Return JSON only.
"""
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )

    raw_result = response.choices[0].message.content.strip()

    try:
        result = json.loads(raw_result)
    except json.JSONDecodeError:
        return {
            "intent": "unknown",
            "specialty": None,
            "doctor": None,
            "clinic": None,
            "requested_information": None,
            "time": None,
            "date": None
        }

    return normalize_request(result)


# ============================================================
# REQUEST NORMALIZATION
# ============================================================

def normalize_request(request: dict) -> dict:
    """
    Clean and validate the AI's output.

    This prevents the understanding layer from returning
    unsupported intents or specialties.
    """

    normalized = {
        "intent": request.get("intent"),
        "specialty": request.get("specialty"),
        "doctor": request.get("doctor"),
        "clinic": request.get("clinic"),
        "requested_information": request.get(
            "requested_information"
        ),
        "time": request.get("time"),
        "date": request.get("date")
    }

    # --------------------------------------------------------
    # Validate intent
    # --------------------------------------------------------

    if normalized["intent"] not in SUPPORTED_INTENTS:
        normalized["intent"] = "unknown"

    # --------------------------------------------------------
    # Validate specialty
    # --------------------------------------------------------

    specialty = normalized["specialty"]

    if specialty:

        specialty_lookup = {
            specialty.lower(): specialty
            for specialty in SUPPORTED_SPECIALTIES
        }

        normalized["specialty"] = specialty_lookup.get(
            specialty.lower()
        )

    # --------------------------------------------------------
    # Clean empty strings
    # --------------------------------------------------------

    for key in normalized:

        if isinstance(normalized[key], str):

            normalized[key] = normalized[key].strip()

            if normalized[key] == "":
                normalized[key] = None

    return normalized


# ============================================================
# LOCAL SPECIALTY UNDERSTANDING
# ============================================================

def understand_specialty(question: str):
    """
    Determine the medical specialty locally.

    This is intentionally separate from the AI understanding
    layer so Atlas can recognize common medical terms without
    spending an API call.

    Returns:

        Dental
        Dermatology
        General Medicine
        Orthopedics
        Gynecology
        None
    """

    if not question:
        return None

    question_lower = question.lower()

    specialty_keywords = {

        "Dental": [
            "tooth",
            "teeth",
            "toothache",
            "tooth pain",
            "dentist",
            "dental",
            "cavity",
            "cavities",
            "gum",
            "gums",
            "braces",
            "wisdom tooth",
            "teeth cleaning",
            "broken tooth"
        ],

        "Dermatology": [
            "skin",
            "skin doctor",
            "skin doc",
            "derma",
            "derm",
            "dermatologist",
            "dermatology",
            "acne",
            "pimple",
            "pimples",
            "rash",
            "eczema",
            "itchy skin",
            "skin problem",
            "skin allergy",
            "hair loss",
            "dandruff"
        ],

        "General Medicine": [
            "fever",
            "headache",
            "migraine",
            "cold",
            "flu",
            "cough",
            "sore throat",
            "stomach pain",
            "stomach",
            "vomiting",
            "nausea",
            "fatigue",
            "dizziness",
            "dizzy",
            "general doctor",
            "general medicine",
            "physician",
            "gp"
        ],

        "Orthopedics": [
            "bone",
            "bones",
            "fracture",
            "broken bone",
            "joint pain",
            "knee pain",
            "back pain",
            "shoulder pain",
            "ankle pain",
            "wrist pain",
            "orthopedic",
            "orthopaedic",
            "orthopedics",
            "ortho"
        ],

        "Gynecology": [
            "gynecology",
            "gynaecology",
            "gynecologist",
            "gynaecologist",
            "gyno",
            "gyne",
            "gyn",
            "period",
            "menstrual",
            "menstruation"
        ]
    }

    scores = {
        specialty: 0
        for specialty in specialty_keywords
    }

    for specialty, keywords in specialty_keywords.items():

        for keyword in keywords:

            if keyword in question_lower:
                scores[specialty] += 1

    best_specialty = max(
        scores,
        key=scores.get
    )

    if scores[best_specialty] == 0:
        return None

    return best_specialty


# ============================================================
# LOCAL DOCTOR UNDERSTANDING
# ============================================================

def understand_doctor(question: str, doctors):
    """
    Find a doctor mentioned in the patient's question.

    The doctors list is supplied by the database layer.

    Returns:
        doctor object
        or None
    """

    if not question:
        return None

    question_lower = question.lower()

    for doctor in doctors:

        doctor_name = doctor.get("name", "").lower()

        if not doctor_name:
            continue

        if doctor_name in question_lower:
            return doctor

    return None


# ============================================================
# LOCAL CLINIC UNDERSTANDING
# ============================================================

def understand_clinic(question: str, clinics):
    """
    Find a clinic mentioned in the patient's question.

    The clinics list is supplied by the database layer.

    Returns:
        clinic object
        or None
    """

    if not question:
        return None

    question_lower = question.lower()

    for clinic in clinics:

        clinic_name = clinic.get("name", "").lower()

        if not clinic_name:
            continue

        if clinic_name in question_lower:
            return clinic

    # --------------------------------------------------------
    # Common shorthand names
    # --------------------------------------------------------

    clinic_aliases = {
        "smile": "Smile Dental Clinic",
        "bright": "Bright Medical Center",
        "city skin": "City Skin Clinic",
        "skin clinic": "City Skin Clinic"
    }

    for alias, clinic_name in clinic_aliases.items():

        if alias in question_lower:

            for clinic in clinics:

                if clinic.get("name", "").lower() == clinic_name.lower():
                    return clinic

    return None


# ============================================================
# LOCAL INTENT UNDERSTANDING
# ============================================================

def understand_intent_locally(question: str):
    """
    Lightweight local intent detection.

    This is useful for obvious requests and can be used
    before calling the AI understanding layer.

    Returns an intent or None.
    """

    if not question:
        return None

    q = question.lower().strip()

    # --------------------------------------------------------
    # Greeting
    # --------------------------------------------------------

    greetings = [
        "hi",
        "hello",
        "hey",
        "hiya",
        "good morning",
        "good afternoon",
        "good evening"
    ]

    if q in greetings:
        return "greeting"

    # --------------------------------------------------------
    # Doctor mentioned
    # --------------------------------------------------------

    doctor_mentioned = (
        "dr " in q
        or "dr." in q
        or "doctor " in q
    )

    # --------------------------------------------------------
    # Doctor appointments
    # --------------------------------------------------------

    appointment_words = [
        "appointment",
        "appointments",
        "availability",
        "available",
        "available times",
        "available time",
        "free time",
        "free times",
        "schedule",
        "slots",
        "times"
    ]

    if doctor_mentioned and any(
        word in q
        for word in appointment_words
    ):
        return "doctor_appointments"

    # --------------------------------------------------------
    # Booking
    # --------------------------------------------------------

    booking_words = [
        "book",
        "booking",
        "reserve",
        "reservation",
        "schedule an appointment",
        "make an appointment"
    ]

    if any(word in q for word in booking_words):
        return "book_appointment"

    # --------------------------------------------------------
    # Phone
    # --------------------------------------------------------

    phone_words = [
        "phone",
        "phone number",
        "telephone",
        "telephone number",
        "contact number",
        "contact"
    ]

    if any(word in q for word in phone_words):
        return "phone"

    # --------------------------------------------------------
    # Opening hours
    # --------------------------------------------------------

    opening_words = [
        "opening hours",
        "opening time",
        "closing time",
        "when does",
        "when do",
        "what time does",
        "what time do",
        "open",
        "close",
        "hours"
    ]

    if any(word in q for word in opening_words):
        return "opening_hours"

    # --------------------------------------------------------
    # Specialty / doctor request
    # --------------------------------------------------------

    specialty = understand_specialty(q)

    doctor_words = [
        "doctor",
        "doctor",
        "specialist",
        "dentist",
        "dermatologist",
        "physician",
        "skin doctor",
        "ortho",
        "gynecologist"
    ]

    if specialty:
        return "find_doctor"

    if any(word in q for word in doctor_words):
        return "find_doctor"

    return None


# ============================================================
# HIGH-LEVEL UNDERSTANDING
# ============================================================

def analyze_question(question: str, doctors=None, clinics=None):
    """
    Main entry point for the understanding layer.

    It combines local understanding with AI understanding.

    IMPORTANT:
    This function does not perform any business action.
    It only produces structured information for the next
    backend layer.
    """

    if not question or not question.strip():
        return {
            "intent": "unknown",
            "specialty": None,
            "doctor": None,
            "clinic": None,
            "requested_information": None,
            "time": None,
            "date": None
        }

    doctors = doctors or []
    clinics = clinics or []

    # --------------------------------------------------------
    # Local understanding
    # --------------------------------------------------------

    local_intent = understand_intent_locally(question)

    local_specialty = understand_specialty(question)

    local_doctor = understand_doctor(
        question,
        doctors
    )

    local_clinic = understand_clinic(
        question,
        clinics
    )

    # --------------------------------------------------------
    # AI understanding
    # --------------------------------------------------------

    try:
        ai_result = understand_request(question)

    except Exception:
        ai_result = {
            "intent": "unknown",
            "specialty": None,
            "doctor": None,
            "clinic": None,
            "requested_information": None,
            "time": None,
            "date": None
        }

    # --------------------------------------------------------
    # Combine local + AI understanding
    # --------------------------------------------------------

    result = {
        "intent": ai_result.get("intent"),
        "specialty": ai_result.get("specialty"),
        "doctor": ai_result.get("doctor"),
        "clinic": ai_result.get("clinic"),
        "requested_information": ai_result.get(
            "requested_information"
        ),
        "time": ai_result.get("time"),
        "date": ai_result.get("date")
    }

    # Local understanding can fill missing information.

    if not result["intent"] or result["intent"] == "unknown":

        if local_intent:
            result["intent"] = local_intent

    if not result["specialty"]:

        result["specialty"] = local_specialty

    if not result["doctor"] and local_doctor:

        result["doctor"] = local_doctor.get("name")

    if not result["clinic"] and local_clinic:

        result["clinic"] = local_clinic.get("name")

    # --------------------------------------------------------
    # Final validation
    # --------------------------------------------------------

    return normalize_request(result)