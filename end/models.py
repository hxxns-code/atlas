from pydantic import BaseModel
from typing import List, Optional


# ============================================================
# ADMIN — DOCTORS
# ============================================================

class DoctorCreate(BaseModel):
    name: str
    specialty: str
    clinic: str
    appointments: List[str] = []


# ============================================================
# ADMIN — CLINICS
# ============================================================

class ClinicCreate(BaseModel):
    name: str
    hours: str
    phone: str
    specialty: str


# ============================================================
# ADMIN — APPOINTMENT SLOTS
# ============================================================

class SlotRequest(BaseModel):
    time: str