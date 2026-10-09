from fastapi import APIRouter, HTTPException

from .models import (
    DoctorCreate,
    ClinicCreate,
    SlotRequest
)

from .actions import (
    get_doctor,
    get_clinic,
    get_all_doctors,
    get_all_clinics,
    get_all_bookings,
    add_doctor,
    add_clinic,
    add_appointment_slot,
    block_appointment_slot
)


router = APIRouter(prefix="/admin")


# ============================================================
# ADMIN — DOCTORS
# ============================================================

@router.get("/doctors")
def list_doctors():

    return {
        "doctors": get_all_doctors()
    }


@router.get("/doctors/{doctor_name}")
def get_doctor_admin(doctor_name: str):

    doctor = get_doctor(doctor_name)

    if doctor is None:

        raise HTTPException(
            status_code=404,
            detail="Doctor not found."
        )

    return doctor


@router.post("/doctors")
def create_doctor(doctor: DoctorCreate):

    result = add_doctor(
        doctor.name,
        doctor.specialty,
        doctor.clinic,
        doctor.appointments
    )

    if not result["success"]:

        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result


# ============================================================
# ADMIN — CLINICS
# ============================================================

@router.get("/clinics")
def list_clinics():

    return {
        "clinics": get_all_clinics()
    }


@router.get("/clinics/{clinic_name}")
def get_clinic_admin(clinic_name: str):

    clinic = get_clinic(clinic_name)

    if clinic is None:

        raise HTTPException(
            status_code=404,
            detail="Clinic not found."
        )

    return clinic


@router.post("/clinics")
def create_clinic(clinic: ClinicCreate):

    result = add_clinic(
        clinic.name,
        clinic.hours,
        clinic.phone,
        clinic.specialty
    )

    if not result["success"]:

        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result


# ============================================================
# ADMIN — APPOINTMENT SLOTS
# ============================================================

@router.patch("/doctors/{doctor_name}/appointments/add")
def add_slot(
    doctor_name: str,
    slot: SlotRequest
):

    result = add_appointment_slot(
        doctor_name,
        slot.time
    )

    if not result["success"]:

        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result


@router.patch("/doctors/{doctor_name}/appointments/block")
def remove_slot(
    doctor_name: str,
    slot: SlotRequest
):

    result = block_appointment_slot(
        doctor_name,
        slot.time
    )

    if not result["success"]:

        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result


# ============================================================
# ADMIN — BOOKINGS
# ============================================================

@router.get("/bookings")
def list_bookings():

    return {
        "bookings": get_all_bookings()
    }


# ============================================================
# ADMIN — DASHBOARD
# ============================================================

@router.get("/dashboard")
def admin_dashboard():

    doctors = get_all_doctors()
    clinics = get_all_clinics()
    bookings = get_all_bookings()

    return {
        "stats": {
            "doctors": len(doctors),
            "clinics": len(clinics),
            "bookings": len(bookings)
        },
        "doctors": doctors,
        "bookings": bookings
    }