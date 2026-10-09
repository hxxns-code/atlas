from fastapi import APIRouter

from .artificial_understanding import analyze_question
from .emergency import detect_emergency_locally
from .data import doctors, clinics
from .actions import (
    get_clinic,
    get_doctor,
    get_doctors_by_specialty,
    book_appointment
)


router = APIRouter()


# ============================================================
# HEALTH CHECK
# ============================================================

@router.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "Atlas backend"
    }


# ============================================================
# MAIN ATLAS REQUEST
# ============================================================

@router.get("/ask")
def ask_atlas(question: str):

    print("\n===================================")
    print("ATLAS REQUEST:", question)

    # --------------------------------------------------------
    # 1. EMERGENCY CHECK
    # --------------------------------------------------------

    if detect_emergency_locally(question):

        return {
            "type": "emergency",
            "message": "Emergency detected."
        }


    # --------------------------------------------------------
    # 2. UNDERSTAND REQUEST
    # --------------------------------------------------------

    try:

        raw_request = analyze_question(
            question,
            doctors=doctors,
            clinics=clinics
        )

        print("UNDERSTANDING:", raw_request)

    except Exception as error:

        print(
            "UNDERSTANDING ERROR:",
            repr(error)
        )

        return {
            "type": "error",
            "message": "Atlas could not understand the request."
        }


    # --------------------------------------------------------
    # 3. EXTRACT REQUEST DATA
    # --------------------------------------------------------

    intent = raw_request.get("intent")
    specialty = raw_request.get("specialty")
    doctor_name = raw_request.get("doctor")
    clinic_name = raw_request.get("clinic")
    requested_information = raw_request.get(
        "requested_information"
    )
    requested_time = raw_request.get("time")
    requested_date = raw_request.get("date")


    print("INTENT:", intent)
    print("SPECIALTY:", specialty)
    print("DOCTOR:", doctor_name)
    print("CLINIC:", clinic_name)
    print("TIME:", requested_time)
    print("DATE:", requested_date)


    # ========================================================
    # 4. GREETING
    # ========================================================

    if intent == "greeting":

        return {
            "type": "text",
            "message": (
                "Hello 👋 I'm Atlas, your AI healthcare "
                "assistant. How can I help you today?"
            )
        }


    # ========================================================
    # 5. FIND DOCTOR
    # ========================================================

    if intent == "find_doctor":

        if not specialty:

            return {
                "type": "text",
                "message": (
                    "Which type of doctor are you looking for?"
                )
            }


        found_doctors = get_doctors_by_specialty(
        specialty
        )


        if not found_doctors:

            return {
                "type": "text",
                "message": (
                    f"I couldn't find any {specialty} "
                    "specialists in the Atlas database."
                )
            }


        return {
        "type": "doctor_list",
        "specialty": specialty,
        "doctors": found_doctors
        }


    # ========================================================
    # 6. DOCTOR APPOINTMENTS
    # ========================================================

    if intent == "doctor_appointments":

        if not doctor_name:

            return {
                "type": "text",
                "message": (
                    "Which doctor's availability "
                    "would you like to see?"
                )
            }


        doctor = get_doctor(
            doctor_name
        )


        if not doctor:

            return {
                "type": "text",
                "message": (
                    "I couldn't find that doctor "
                    "in the Atlas database."
                )
            }


        return {
            "type": "doctor_appointments",
            "doctor": doctor["name"],
            "clinic": doctor["clinic"],
            "appointments": doctor["appointments"]
        }


    # ========================================================
    # 7. BOOK APPOINTMENT
    # ========================================================

    if intent == "book_appointment":

        if not doctor_name:

            return {
                "type": "booking_required",
                "message": (
                    "Which doctor would you like "
                    "to book an appointment with?"
                )
            }


        doctor = get_doctor(
            doctor_name
        )


        if not doctor:

            return {
                "type": "text",
                "message": (
                    "I couldn't find that doctor "
                    "in the Atlas database."
                )
            }


        # -----------------------------------------------
        # No time supplied
        # -----------------------------------------------

        if not requested_time:

            return {
                "type": "booking_time_required",
                "doctor": doctor["name"],
                "clinic": doctor["clinic"],
                "available_times": doctor["appointments"]
            }


        # -----------------------------------------------
        # Attempt booking
        # -----------------------------------------------

        return book_appointment(
            doctor_name,
            requested_time
        )


    # ========================================================
    # 8. CLINIC OPENING HOURS
    # ========================================================

    if intent == "opening_hours":

        if not clinic_name:

            return {
                "type": "text",
                "message": (
                    "Which clinic would you like "
                    "the opening hours for?"
                )
            }


        clinic = get_clinic(
            clinic_name
        )


        if not clinic:

            return {
                "type": "text",
                "message": (
                    "I couldn't find that clinic "
                    "in the Atlas database."
                )
            }


        hours = clinic["hours"]


        if requested_information == "opening_time":

            return {
                "type": "clinic_hours",
                "clinic": clinic["name"],
                "opening_time": hours.split("-")[0].strip()
            }


        if requested_information == "closing_time":

            return {
                "type": "clinic_hours",
                "clinic": clinic["name"],
                "closing_time": hours.split("-")[1].strip()
            }


        return {
            "type": "clinic_hours",
            "clinic": clinic["name"],
            "hours": hours
        }


    # ========================================================
    # 9. PHONE
    # ========================================================

    if intent == "phone":

        if not clinic_name:

            return {
                "type": "text",
                "message": (
                    "Which clinic would you like "
                    "the contact number for?"
                )
            }


        clinic = get_clinic(
            clinic_name
        )


        if not clinic:

            return {
                "type": "text",
                "message": (
                    "I couldn't find that clinic "
                    "in the Atlas database."
                )
            }


        return {
            "type": "clinic_phone",
            "clinic": clinic["name"],
            "phone": clinic["phone"]
        }


    # ========================================================
    # 10. UNKNOWN
    # ========================================================

    return {
        "type": "unknown",
        "message": (
            "I'm not quite sure what you're looking for yet. "
            "I can help with doctors, appointments, "
            "clinic hours, and contact information."
        )
    }