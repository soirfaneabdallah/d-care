# Fichier : backend/app/api/v1/api.py

from fastapi import APIRouter

from app.api.v1.endpoints import (
    appointments,
    auth,
    consultations,
    health,
    medical_records,
    organizations,
    patients,
    professionals,
    users,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(patients.router)
api_router.include_router(professionals.router)
api_router.include_router(organizations.router)
api_router.include_router(appointments.router)
api_router.include_router(consultations.router)
api_router.include_router(medical_records.router)
