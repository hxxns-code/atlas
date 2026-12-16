from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from openai import OpenAI
from dotenv import load_dotenv
import os
import json

# -----------------------------------
# SETUP
# -----------------------------------

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

app = FastAPI()
templates = Jinja2Templates(directory=os.path.dirname(os.path.abspath(__file__)))
# -----------------------------------
# DATABASE
# -----------------------------------

clinics = [
    {
        "name": "Smile Dental Clinic",
        "hours": "9 AM - 6 PM",
        "phone": "+968 12345678",
        "specialty": "Dental"
    },
    {
        "name": "Bright Medical Center",
        "hours": "8 AM - 8 PM",
        "phone": "+968 87654321",
        "specialty": "General Medicine"
    },
    {
        "name": "City Skin Clinic",
        "hours": "10 AM - 5 PM",
        "phone": "+968 22223333",
        "specialty": "Dermatology"
    }
]

doctors = [
    {
        "name": "Dr. Ahmed",
        "specialty": "Dental",
        "clinic": "Smile Dental Clinic",
        "appointments": [
            "9:00 AM",
            "10:00 AM",
            "2:00 PM"
        ],
        "booked": []
    },

    {
        "name": "Dr. Sarah",
        "specialty": "General Medicine",
        "clinic": "Bright Medical Center",
        "appointments": [
            "11:00 AM",
            "1:00 PM",
            "4:00 PM"
        ],
        "booked": []
    },

    {
        "name": "Dr. Omar",
        "specialty": "Dermatology",
        "clinic": "City Skin Clinic",
        "appointments": [
            "10:30 AM",
            "12:30 PM",
            "3:30 PM"
        ],
        "booked": []
    },

    {
        "name": "Dr. Lina",
        "specialty": "Dermatology",
        "clinic": "Bright Medical Center",
        "appointments": [
            "9:30 AM",
            "1:30 PM",
            "5:00 PM"
        ],
        "booked": []
    },

    {
        "name": "Dr. Khalid",
        "specialty": "Dermatology",
        "clinic": "City Skin Clinic",
        "appointments": [
            "11:00 AM",
            "2:30 PM",
            "4:30 PM"
        ],
        "booked": []
    }
]





# -----------------------------------
# BOOKINGS
# -----------------------------------

bookings = []


def is_time_available(doctor, time):
    return time in doctor["appointments"]


def create_booking(doctor, time, date=None):

    if not is_time_available(doctor, time):
        return False

    booking = {
        "doctor": doctor["name"],
        "clinic": doctor["clinic"],
        "time": time,
        "date": date or "Today"
    }

    bookings.append(booking)

    doctor["appointments"].remove(time)

    return booking

# -----------------------------------
# SEARCH FUNCTIONS
# -----------------------------------

def find_clinic(question):
    for clinic in clinics:
        if clinic["name"].lower() in question.lower():
            return clinic

    return None


def find_doctors_by_specialty(specialty):
    matching_doctors = []

    for doctor in doctors:
        if doctor["specialty"].lower() == specialty.lower():
            matching_doctors.append(doctor)

    return matching_doctors


# -----------------------------------
# ACTION LAYER
# -----------------------------------

def get_available_doctors(specialty=None):

    if specialty:
        return find_doctors_by_specialty(specialty)

    return doctors


def get_doctor(name):

    print("GET_DOCTOR CALLED WITH:", name)

    for doctor in doctors:

        print("CHECKING DOCTOR:", doctor["name"])

        if doctor["name"].lower() == name.lower():

            print("DOCTOR MATCH FOUND:", doctor["name"])

            return doctor

    print("NO DOCTOR MATCH")

    return None


def book_appointment(doctor_name, requested_time):
    print("BOOK_APPOINTMENT FUNCTION STARTED")
    doctor = get_doctor(doctor_name)

    if doctor is None:
        return {
            "type": "text",
            "answer": "I couldn't find that doctor."
        }

    print("BOOKED LIST:", doctor["booked"])
    print("REQUESTED TIME:", requested_time)


    if requested_time not in doctor["appointments"]:
        return {
            "type": "booking_unavailable",
            "doctor": doctor["name"],
            "clinic": doctor["clinic"],
            "requested_time": requested_time,
            "available_times": doctor["appointments"]
        }

    if requested_time in doctor["booked"]:
        return {
            "type": "booking_unavailable",
            "doctor": doctor["name"],
            "clinic": doctor["clinic"],
            "requested_time": requested_time,
            "available_times": [
                time
                for time in doctor["appointments"]
                if time not in doctor["booked"]
            ]
        }

    doctor["booked"].append(requested_time)

    return {
        "type": "booking_confirmation",
        "doctor": doctor["name"],
        "clinic": doctor["clinic"],
        "time": requested_time
    }


def get_doctor_appointments(name):

    doctor = get_doctor(name)

    if doctor is None:
        return None

    return doctor["appointments"]


def get_clinic_info(clinic_name):

    for clinic in clinics:

        if clinic["name"].lower() == clinic_name.lower():
            return clinic

    return None


def find_doctor_in_question(question):

    question_lower = question.lower()

    for doctor in doctors:

        if doctor["name"].lower() in question_lower:
            return doctor

    return None



def doctor_lookup_action(question):

    doctor = find_doctor_in_question(question)

    if doctor is None:
        return {
            "type": "text",
            "answer": "I'm sorry, I couldn't find that doctor."
        }

    return {
        "type": "doctor",
        "doctor": doctor
    }
# -----------------------------------
# FORMATTING
# -----------------------------------

def format_doctors(doctors):
    response = ""

    for doctor in doctors:
        response += f"👨‍⚕️ {doctor['name']}\n"
        response += f"🏥 {doctor['clinic']}\n"
        response += "📅 Available appointments:\n"

        for appointment in doctor["appointments"]:
            response += f"• {appointment}\n"

        response += "\n"

    return response

# -----------------------------------
# FAST LOCAL INTELLIGENCE
# -----------------------------------

SPECIALTY_KEYWORDS = {
    "Dental": [
        "tooth", "teeth", "toothache", "tooth pain",
        "dental", "dentist", "cavity", "cavities",
        "gum", "gums", "braces", "wisdom tooth",
        "teeth cleaning", "broken tooth"
    ],

    "Dermatology": [
        "skin", "acne", "rash", "pimple", "pimples",
        "eczema", "itchy skin", "skin problem",
        "skin allergy", "hair loss", "dandruff"
    ],

    "General Medicine": [
        "fever", "headache", "migraine", "cold",
        "flu", "cough", "sore throat", "stomach",
        "stomach pain", "vomiting", "nausea",
        "fatigue", "dizziness", "general doctor",
        "general medicine"
    ]
}


# -----------------------------------
# EMERGENCY DETECTION
# -----------------------------------
EMERGENCY_KEYWORDS = [
    # General emergency phrases
    "medical emergency",
    "this is a medical emergency",
    "emergency",

    # Cardiac
    "heart attack",
    "chest pain",
    "severe chest pain",
    "heart is hurting",
    "pressure in my chest",

    # Breathing
    "can't breathe",
    "cannot breathe",
    "difficulty breathing",
    "trouble breathing",
    "not breathing",
    "stopped breathing",

    # ...
]


def detect_emergency_locally(question):

    question_lower = question.lower().strip()

    for keyword in EMERGENCY_KEYWORDS:

        if keyword in question_lower:
            return True

    return False


def detect_specialty_locally(question):
    """
    Try to determine the medical specialty without using AI.
    Returns a specialty or None.
    """

    question_lower = question.lower()

    scores = {
        "Dental": 0,
        "Dermatology": 0,
        "General Medicine": 0
    }

    for specialty, keywords in SPECIALTY_KEYWORDS.items():

        for keyword in keywords:

            if keyword in question_lower:
                scores[specialty] += 1

    best_specialty = max(scores, key=scores.get)

    if scores[best_specialty] == 0:
        return None

    return best_specialty


def detect_intent_locally(question):

    q = question.lower().strip()

    # --------------------------------
    # GREETINGS
    # --------------------------------

    greetings = [
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening",
        "hiya"
    ]

    if q in greetings or any(q.startswith(g + " ") for g in greetings):
        return "greeting"


    # --------------------------------
    # DOCTOR APPOINTMENTS
    # --------------------------------
    # IMPORTANT:
    # Check this BEFORE opening-hours
    # because phrases like "when is" can
    # also appear in doctor availability
    # questions.
    # --------------------------------

    appointment_keywords = [
        "appointment",
        "appointments",
        "available",
        "availability",
        "free time",
        "free times",
        "available time",
        "available times",
        "what time is dr",
        "when is dr",
        "when is doctor",
        "what time does dr",
        "what time is doctor"
    ]

    doctor_name_mentioned = any(
        doctor["name"].lower() in q
        for doctor in doctors
    )

    if (
        doctor_name_mentioned
        and any(word in q for word in appointment_keywords)
    ):
        return "doctor_appointments"


    # --------------------------------
    # PHONE / CONTACT
    # --------------------------------

    phone_keywords = [
        "phone",
        "telephone",
        "contact",
        "phone number",
        "contact number",
        "telephone number"
    ]

    if any(word in q for word in phone_keywords):
        return "phone"


    # --------------------------------
    # OPENING HOURS
    # --------------------------------

    hours_keywords = [
        "opening hours",
        "opening time",
        "closing time",
        "when does",
        "when do",
        "open",
        "close",
        "hours"
    ]

    if any(word in q for word in hours_keywords):
        return "opening_hours"


    # --------------------------------
    # GENERAL DOCTOR / SPECIALIST REQUEST
    # --------------------------------

    doctor_keywords = [
        "doctor",
        "dr.",
        "specialist",
        "dentist",
        "dermatologist",
        "physician",
        "book",
        "consult",
        "see a doctor",
        "need a doctor"
    ]

    specialty = detect_specialty_locally(q)

    if any(word in q for word in doctor_keywords) or specialty:
        return "find_doctor"


    # --------------------------------
    # NO CONFIDENT LOCAL MATCH
    # --------------------------------

    return None

# -----------------------------------
# AI FALLBACK
# -----------------------------------

def understand_question(question):

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": """
You are Atlas.

Classify the user's request.

Return exactly one:

greeting
opening_hours
phone
find_doctor
general_question
doctor_appointments
unknown

Rules:

Greeting -> greeting

* If the user says hello, hi, hey, good morning, good afternoon, or any greeting, return greeting.

* If the user wants to book, find, see, visit, consult or needs a doctor because of symptoms or a medical problem, return find_doctor.

* If they ask for the available appointment times, schedule, or availability of a specific doctor, return doctor_appointments.

* If they ask when a clinic opens or closes, return opening_hours.

* If they ask for a clinic phone number or contact number, return phone.

* Otherwise return unknown.

Do not explain.
Do not use punctuation.
Return only one word.



Return ONLY the category.
"""
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )

    return response.choices[0].message.content.strip().lower()


def understand_specialty(question):

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": """
Identify the appropriate medical specialty.

Return ONLY one of:

Dental
Dermatology
General Medicine

Examples:

Tooth pain -> Dental
Teeth cleaning -> Dental
Broken tooth -> Dental
Braces -> Dental

Acne -> Dermatology
Skin rash -> Dermatology
Eczema -> Dermatology
Skin problem -> Dermatology

Fever -> General Medicine
Headache -> General Medicine
Cough -> General Medicine
Stomach pain -> General Medicine

Return ONLY the specialty.
"""
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )

    return response.choices[0].message.content.strip()


# -----------------------------------
# BUSINESS LOGIC
# -----------------------------------

def get_opening_hours(clinic, question):

    hours = clinic["hours"]

    if "close" in question.lower() or "closing" in question.lower():
        return f"We close at {hours.split('-')[1].strip()}."

    if "open" in question.lower() or "opening" in question.lower():
        return f"We open at {hours.split('-')[0].strip()}."

    return f"We're open from {hours.replace('-', 'to')}."


def get_phone_number(clinic):
    return clinic["phone"]


def recommend_doctor(question):

    question_lower = question.lower()

    # --------------------------------
    # 1. Detect specialty locally
    # --------------------------------

    specialty = detect_specialty_locally(question)


    # --------------------------------
    # 2. Detect whether this is
    #    actually symptom-based
    # --------------------------------

    symptom_keywords = [
        "pain",
        "hurt",
        "hurts",
        "ache",
        "acne",
        "rash",
        "fever",
        "headache",
        "migraine",
        "cough",
        "cold",
        "flu",
        "dizzy",
        "dizziness",
        "nausea",
        "vomiting",
        "itch",
        "itchy",
        "swelling",
        "swollen",
        "bleeding",
        "infection",
        "tired",
        "fatigue",
        "stomach",
        "sore"
    ]

    has_symptoms = any(
        keyword in question_lower
        for keyword in symptom_keywords
    )


    # --------------------------------
    # 3. If no specialty is known
    # --------------------------------

    if specialty is None:

        return {
            "type": "text",
            "answer": (
                "Of course. I can help you find the right doctor. "
                "Which type of healthcare specialist are you looking for?"
            )
        }


    # --------------------------------
    # 4. Find doctors
    # --------------------------------

    doctors_found = find_doctors_by_specialty(specialty)


    # --------------------------------
    # 5. Build the response
    # --------------------------------

    if has_symptoms:

        message = (
            "I can help you find the right specialist.\n\n"
            "I can't provide medical advice or diagnose medical conditions.\n\n"
            f"Based on what you've described, a {specialty} "
            "specialist would be an appropriate healthcare "
            "professional to consult."
        )

    else:

        message = (
            f"Here are the {specialty} specialists currently "
            "available through Atlas."
        )


    return {
        "type": "doctor_list",
        "message": message,
        "specialty": specialty,
        "doctors": doctors_found
    }



def doctor_appointments_action(question):

    doctor = find_doctor_in_question(question)

    if doctor is None:
        return {
            "type": "text",
            "answer": "I'm sorry, I couldn't find that doctor."
        }

    return {
        "type": "doctor_appointments",
        "doctor": doctor["name"],
        "clinic": doctor["clinic"],
        "appointments": doctor["appointments"]
    }




def booking_action(doctor_name, requested_time, requested_date):

    if not doctor_name:
        return {
            "type": "text",
            "answer": "Which doctor would you like to book?"
        }

    doctor = get_doctor(doctor_name)

    if doctor is None:
        return {
            "type": "text",
            "answer": "I couldn't find that doctor."
        }

    if not requested_time:
        return {
            "type": "text",
            "answer": f"What time would you like to book with {doctor['name']}?"
        }

    if requested_time not in doctor["appointments"]:
        available = ", ".join(doctor["appointments"])

        return {
            "type": "text",
            "answer": (
                f"{doctor['name']} isn't available at {requested_time}. "
                f"Available times are: {available}."
            )
        }

    return {
        "type": "booking_confirmation",
        "doctor": doctor["name"],
        "clinic": doctor["clinic"],
        "time": requested_time,
        "date": requested_date or "Today"
    }


# -----------------------------------
# MANAGER
# -----------------------------------

def emergency_action():

    return {
        "type": "emergency",
        "answer": (
            "🚨 This may be a medical emergency.\n\n"
            "Please call Oman emergency services immediately at 9999 "
            "or go to the nearest emergency department.\n\n"
            "Do not wait for an appointment through Atlas.\n\n"
            "Atlas cannot diagnose or treat medical emergencies."
        ),
        "emergency_number": "9999"
    }



# -----------------------------------
# CONVERSATION CONTEXT
# -----------------------------------

conversation_context = {
    "clinic": None,
    "doctor": None,
    "specialty": None
}


def remember_clinic(clinic):
    if clinic:
        conversation_context["clinic"] = clinic


def remember_doctor(doctor):
    if doctor:
        conversation_context["doctor"] = doctor


def get_remembered_clinic():
    return conversation_context["clinic"]




def understand_request(question):

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": """
You are the understanding layer of Atlas, an AI healthcare receptionist.

Your job is to understand what the patient means, even when they:

- make spelling mistakes
- use abbreviations
- use slang
- use short forms
- write incomplete sentences
- use informal language
- phrase the same request in different ways

Do NOT answer the patient.

Return ONLY valid JSON.

Use this structure:

{
    "intent": "",
    "specialty": null,
    "doctor": null,
    "clinic": null,
    "requested_information": null,
    "time": null,
    "date": null
}


AVAILABLE INTENTS:

greeting
opening_hours
phone
find_doctor
doctor_appointments
book_appointment
check_open_status
general_question
unknown


SPECIALTIES:

Dental
Dermatology
General Medicine
Orthopedics
Gynecology


SPECIALTY UNDERSTANDING:

Understand abbreviations and informal terms.

Examples:

"derma" -> Dermatology
"derm" -> Dermatology
"skin doc" -> Dermatology
"ortho" -> Orthopedics
"orthopedic" -> Orthopedics
"gyne" -> Gynecology
"gyno" -> Gynecology
"gyn" -> Gynecology
"dentist" -> Dental
"teeth doctor" -> Dental
"GP" -> General Medicine
"general doctor" -> General Medicine


INTENT RULES:

If the patient wants to find, see, book, consult,
or asks which doctors are available for a specialty:

intent = find_doctor


If the patient asks for appointment times or availability
of a specific doctor:

intent = doctor_appointments

If the patient wants to book, reserve, schedule, or make an appointment
with a specific doctor:

intent = book_appointment


If the patient asks when a clinic opens or closes:

intent = opening_hours

Use requested_information:

"opening_time"
"closing_time"
"hours"


If the patient asks whether a clinic is currently open,
or whether they can come at a particular time:

intent = check_open_status


If the patient asks for a phone number or contact number:

intent = phone


If the patient says hello, hi, hey, good morning, etc.:

intent = greeting


EXAMPLES:

Patient:
"what derma docs are available"

Return:

{
    "intent": "find_doctor",
    "specialty": "Dermatology",
    "doctor": null,
    "clinic": null,
    "requested_information": null,
    "time": null,
    "date": null
}


Patient:
"any ortho docs?"

Return:

{
    "intent": "find_doctor",
    "specialty": "Orthopedics",
    "doctor": null,
    "clinic": null,
    "requested_information": null,
    "time": null,
    "date": null
}



Patient:
"book Dr Omar at 12:30"

Return:

{
    "intent": "booking",
    "specialty": "Dermatology",
    "doctor": "Dr. Omar",
    "clinic": null,
    "requested_information": "booking",
    "time": "12:30 PM",
    "date": null
}


Patient:
"wat time does smile close"

Return:

{
    "intent": "opening_hours",
    "specialty": null,
    "doctor": null,
    "clinic": "Smile Dental Clinic",
    "requested_information": "closing_time",
    "time": null,
    "date": null
}


Patient:
"is smile open at 5:30"

Return:

{
    "intent": "check_open_status",
    "specialty": null,
    "doctor": null,
    "clinic": "Smile Dental Clinic",
    "requested_information": null,
    "time": "5:30 PM",
    "date": null
}


Patient:
"dr sarah times?"

Return:

{
    "intent": "doctor_appointments",
    "specialty": null,
    "doctor": "Dr. Sarah",
    "clinic": null,
    "requested_information": "appointments",
    "time": null,
    "date": null
}


Patient:
"hi"

Return:

{
    "intent": "greeting",
    "specialty": null,
    "doctor": null,
    "clinic": null,
    "requested_information": null,
    "time": null,
    "date": null
}


Patient:
"my tooth hurts"

Return:

{
    "intent": "find_doctor",
    "specialty": "Dental",
    "doctor": null,
    "clinic": null,
    "requested_information": null,
    "time": null,
    "date": null
}


IMPORTANT:

Never invent a clinic name.

Never invent a doctor name.

Never invent an appointment.

Never invent opening hours.

If something is not mentioned or cannot confidently be inferred,
return null.

Return JSON only.
"""
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )

    return response.choices[0].message.content.strip()

def answer_question(question):

    print("QUESTION:", question)

    # -----------------------------------
    # EMERGENCY CHECK
    # -----------------------------------

    if detect_emergency_locally(question):

        print("EMERGENCY DETECTED")

        return emergency_action()

    # -----------------------------------
    # AI UNDERSTANDING
    # -----------------------------------

    try:

        raw_request = understand_request(question)

        print("AI REQUEST:", raw_request)

        request_data = json.loads(raw_request)

    except Exception as error:

        print("AI UNDERSTANDING ERROR:", error)

        return {
            "type": "text",
            "answer": (
                "I'm not quite sure what you're looking for yet. "
                "I can help with doctors, clinics, appointments, "
                "opening hours, or contact information."
            )
        }


    intent = request_data.get("intent")

    specialty = request_data.get("specialty")

    doctor_name = request_data.get("doctor")

    clinic_name = request_data.get("clinic")

    requested_information = request_data.get(
        "requested_information"
    )

    requested_time = request_data.get("time")

    requested_date = request_data.get("date")


    print("INTENT:", intent)
    print("SPECIALTY:", specialty)
    print("DOCTOR:", doctor_name)
    print("CLINIC:", clinic_name)
    print("REQUESTED INFO:", requested_information)
    print("TIME:", requested_time)
    print("DATE:", requested_date)


    # -----------------------------------
    # REMEMBER CLINIC
    # -----------------------------------

    clinic = None

    if clinic_name:

        clinic = get_clinic_info(clinic_name)

        if clinic:
            remember_clinic(clinic)


    else:

        clinic = get_remembered_clinic()


    # -----------------------------------
    # GREETING
    # -----------------------------------

    if intent == "greeting":

        return {
            "type": "text",
            "answer": (
                "Hello 👋 I'm Atlas, your AI healthcare assistant. "
                "How can I help you today?"
            )
        }


    # -----------------------------------
    # OPENING HOURS
    # -----------------------------------

    elif intent == "opening_hours":

        if clinic is None:

            return {
                "type": "text",
                "answer": (
                    "Of course. Which clinic would you like to "
                    "know the opening hours for?"
                )
            }


        hours = clinic["hours"]


        if requested_information == "closing_time":

            closing_time = hours.split("-")[1].strip()

            return {
                "type": "text",
                "answer": f"We close at {closing_time}."
            }


        elif requested_information == "opening_time":

            opening_time = hours.split("-")[0].strip()

            return {
                "type": "text",
                "answer": f"We open at {opening_time}."
            }


        else:

            return {
                "type": "text",
                "answer": (
                    f"We're open from "
                    f"{hours.replace('-', 'to')}."
                )
            }


    # -----------------------------------
    # PHONE
    # -----------------------------------

    elif intent == "phone":

        if clinic is None:

            return {
                "type": "text",
                "answer": (
                    "Of course. Which clinic would you like "
                    "the contact number for?"
                )
            }


        return {
            "type": "text",
            "answer": get_phone_number(clinic)
        }


    # -----------------------------------
    # FIND DOCTOR
    # -----------------------------------

    elif intent == "find_doctor":

        if specialty is None:

            return recommend_doctor(question)


        doctors_found = find_doctors_by_specialty(
            specialty
        )


        if not doctors_found:

            return {
                "type": "text",
                "answer": (
                    f"I couldn't find any {specialty} "
                    "specialists in the current Atlas database."
                )
            }


        return {
            "type": "doctor_list",
            "message": (
                f"Here are the {specialty} specialists "
                "currently available through Atlas."
            ),
            "specialty": specialty,
            "doctors": doctors_found
        }



    # -----------------------------------
    # BOOKING
    # -----------------------------------

    elif intent == "booking":

        return booking_action(
            doctor_name,
            requested_time,
            requested_date
        )




       # -----------------------------------
    # BOOK APPOINTMENT
    # -----------------------------------

    elif intent == "book_appointment":
        print("BOOKING BRANCH REACHED")

        if doctor_name is None:

            return {
                "type": "text",
                "answer": (
                    "Sure. Which doctor would you like to book?"
                )
            }

        doctor = get_doctor(doctor_name)
        print("DOCTOR FOUND:", doctor)

        if doctor is None:

            return {
                "type": "text",
                "answer": (
                    "I couldn't find that doctor in the "
                    "current Atlas database."
                )
            }
        print("REQUESTED TIME:", requested_time)
        if requested_time is None:

            available_times = [
                time
                for time in doctor["appointments"]
                if time not in doctor["booked"]
            ]

            return {
                "type": "booking_time_required",
                "doctor": doctor["name"],
                "clinic": doctor["clinic"],
                "available_times": available_times
            }


        print("CALLING BOOK_APPOINTMENT")
        return book_appointment(
            doctor["name"],
            requested_time
        )


    # -----------------------------------
    # DOCTOR APPOINTMENTS
    # -----------------------------------

    elif intent == "doctor_appointments":

        if doctor_name:

            doctor = get_doctor(doctor_name)

            if doctor:

                return {
                    "type": "doctor_appointments",
                    "doctor": doctor["name"],
                    "clinic": doctor["clinic"],
                    "appointments": doctor["appointments"]
                }


        return {
            "type": "text",
            "answer": "Which doctor's availability would you like to see?"
        }


    # -----------------------------------
    # CHECK OPEN STATUS
    # -----------------------------------

    elif intent == "check_open_status":

        if clinic is None:

            return {
                "type": "text",
                "answer": (
                    "Which clinic would you like me to check?"
                )
            }


        hours = clinic["hours"]

        return {
            "type": "text",
            "answer": (
                f"{clinic['name']} is listed as being open "
                f"{hours.replace('-', 'to')}."
            )
        }


    # -----------------------------------
    # GENERAL QUESTION
    # -----------------------------------

    elif intent == "general_question":

        return {
            "type": "text",
            "answer": (
                "That's outside what I can currently help with. "
                "I can help with doctors, clinics, appointments, "
                "opening hours, and contact information."
            )
        }


    # -----------------------------------
    # UNKNOWN
    # -----------------------------------

    else:

        return {
            "type": "text",
            "answer": (
                "I'm not quite sure what you're looking for yet. "
                "I can help with doctors, clinics, appointments, "
                "opening hours, or contact information."
            )
        }
# -----------------------------------
# ROUTES
# -----------------------------------

# HOME
@app.get("/", response_class=HTMLResponse)
@app.get("/index.html", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


# OUR STORY
@app.get("/our-story", response_class=HTMLResponse)
@app.get("/our-story.html", response_class=HTMLResponse)
def our_story(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="our-story.html"
    )


# PACKAGES
@app.get("/packages", response_class=HTMLResponse)
@app.get("/packages.html", response_class=HTMLResponse)
def packages(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="packages.html"
    )


# CONTACT
@app.get("/contact", response_class=HTMLResponse)
@app.get("/contact.html", response_class=HTMLResponse)
def contact(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="contact.html"
    )


# -----------------------------------
# ATLAS AI API
# -----------------------------------

@app.get("/ask")
def ask(question: str):

    print("\n========================================")
    print("ATLAS QUESTION:", question)

    try:

        result = answer_question(question)

        print("ATLAS RESULT:", result)
        print("ATLAS RESULT TYPE:", type(result))

        if result is None:
            return {
                "type": "text",
                "answer": "I'm sorry, Atlas couldn't process that request."
            }

        if not isinstance(result, dict):
            return {
                "type": "text",
                "answer": "I'm sorry, Atlas returned an unexpected response."
            }

        if "type" not in result:
            result["type"] = "text"

        if "answer" not in result and result["type"] == "text":
            result["answer"] = (
                "I'm sorry, I couldn't process that request."
            )

        print("ATLAS FINAL RESPONSE:", result)

        return result

    except Exception as error:

        print("ATLAS /ask ERROR:", repr(error))

        return {
            "type": "text",
            "answer": (
                "I'm having trouble processing that request right now."
            )
        }