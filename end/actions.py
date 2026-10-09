from .data import clinics, doctors, bookings


# ============================================================
# CLINIC ACTIONS
# ============================================================

def get_clinic(clinic_name: str):
    """
    Find a clinic by name.

    Returns:
        clinic dictionary
        or None if not found
    """

    if not clinic_name:
        return None

    clinic_name = clinic_name.lower().strip()

    for clinic in clinics:
        if clinic["name"].lower() == clinic_name:
            return clinic

    return None


def get_clinic_hours(clinic_name: str):
    """
    Return the opening hours of a clinic.
    """

    clinic = get_clinic(clinic_name)

    if clinic is None:
        return None

    return clinic["hours"]


def get_clinic_phone(clinic_name: str):
    """
    Return the phone number of a clinic.
    """

    clinic = get_clinic(clinic_name)

    if clinic is None:
        return None

    return clinic["phone"]


# ============================================================
# DOCTOR ACTIONS
# ============================================================

def get_doctor(doctor_name: str):
    """
    Find a doctor by name.

    Returns:
        doctor dictionary
        or None if not found
    """

    if not doctor_name:
        return None

    doctor_name = doctor_name.lower().strip()

    for doctor in doctors:
        if doctor["name"].lower() == doctor_name:
            return doctor

    return None


def get_doctors_by_specialty(specialty: str):
    """
    Return all doctors belonging to a specialty.
    """

    if not specialty:
        return []

    specialty = specialty.lower().strip()

    matching_doctors = []

    for doctor in doctors:

        if doctor["specialty"].lower() == specialty:
            matching_doctors.append(doctor)

    return matching_doctors


def get_doctor_appointments(doctor_name: str):
    """
    Return the currently available appointments
    for a specific doctor.
    """

    doctor = get_doctor(doctor_name)

    if doctor is None:
        return None

    return doctor["appointments"]


# ============================================================
# APPOINTMENT ACTIONS
# ============================================================

def is_appointment_available(
    doctor_name: str,
    requested_time: str
):
    """
    Check whether a specific appointment time
    is currently available.
    """

    doctor = get_doctor(doctor_name)

    if doctor is None:
        return False

    return requested_time in doctor["appointments"]


def book_appointment(
    doctor_name: str,
    requested_time: str,
    requested_date: str = None
):
    """
    Book an appointment.

    This function:
    1. Finds the doctor
    2. Checks the requested time
    3. Creates the booking
    4. Removes the time from available appointments

    Returns a structured result.
    """

    doctor = get_doctor(doctor_name)

    if doctor is None:

        return {
            "success": False,
            "type": "doctor_not_found",
            "message": "I couldn't find that doctor."
        }

    if requested_time not in doctor["appointments"]:

        return {
            "success": False,
            "type": "appointment_unavailable",
            "doctor": doctor["name"],
            "clinic": doctor["clinic"],
            "requested_time": requested_time,
            "available_times": doctor["appointments"]
        }

    booking = {
        "doctor": doctor["name"],
        "clinic": doctor["clinic"],
        "time": requested_time,
        "date": requested_date or "Today"
    }

    bookings.append(booking)

    doctor["appointments"].remove(requested_time)

    return {
        "success": True,
        "type": "booking_confirmation",
        "booking": booking
    }


# ============================================================
# OPEN STATUS
# ============================================================

def check_clinic_open_status(clinic_name: str):
    """
    Return the clinic's listed operating hours.

    This does not yet calculate real-time opening status.
    That will be added later when we build proper
    date/time handling.
    """

    clinic = get_clinic(clinic_name)

    if clinic is None:
        return None

    return {
        "clinic": clinic["name"],
        "hours": clinic["hours"]
    }


# ============================================================
# ADMIN ACTIONS
# ============================================================
#
# These functions are used ONLY by the admin routes.
# No AI understanding layer is involved for any of these —
# staff supply exact, structured data directly.
#
# ============================================================


def get_all_doctors():
    """
    Return every doctor in the Atlas database.
    """

    return doctors


def get_all_clinics():
    """
    Return every clinic in the Atlas database.
    """

    return clinics


def get_all_bookings():
    """
    Return every booking made so far.
    """

    return bookings


def add_doctor(
    name: str,
    specialty: str,
    clinic: str,
    appointments: list = None
):
    """
    Add a new doctor to the Atlas database.

    Fails if a doctor with the same name already exists.
    """

    if get_doctor(name) is not None:

        return {
            "success": False,
            "message": f"A doctor named {name} already exists."
        }

    new_doctor = {
        "name": name,
        "specialty": specialty,
        "clinic": clinic,
        "appointments": appointments or [],
        "booked": []
    }

    doctors.append(new_doctor)

    return {
        "success": True,
        "doctor": new_doctor
    }


def add_clinic(
    name: str,
    hours: str,
    phone: str,
    specialty: str
):
    """
    Add a new clinic to the Atlas database.

    Fails if a clinic with the same name already exists.
    """

    if get_clinic(name) is not None:

        return {
            "success": False,
            "message": f"A clinic named {name} already exists."
        }

    new_clinic = {
        "name": name,
        "hours": hours,
        "phone": phone,
        "specialty": specialty
    }

    clinics.append(new_clinic)

    return {
        "success": True,
        "clinic": new_clinic
    }


def add_appointment_slot(doctor_name: str, time: str):
    """
    Add an available appointment slot back onto a doctor's
    schedule (e.g. staff opening up a new time).
    """

    doctor = get_doctor(doctor_name)

    if doctor is None:

        return {
            "success": False,
            "message": "I couldn't find that doctor."
        }

    if time in doctor["appointments"]:

        return {
            "success": False,
            "message": f"{time} is already an available slot."
        }

    doctor["appointments"].append(time)

    return {
        "success": True,
        "doctor": doctor["name"],
        "appointments": doctor["appointments"]
    }


def block_appointment_slot(doctor_name: str, time: str):
    """
    Remove an appointment slot from a doctor's schedule
    (e.g. staff blocking a time the doctor isn't available).
    """

    doctor = get_doctor(doctor_name)

    if doctor is None:

        return {
            "success": False,
            "message": "I couldn't find that doctor."
        }

    if time not in doctor["appointments"]:

        return {
            "success": False,
            "message": f"{time} is not currently an available slot."
        }

    doctor["appointments"].remove(time)

    return {
        "success": True,
        "doctor": doctor["name"],
        "appointments": doctor["appointments"]
    }