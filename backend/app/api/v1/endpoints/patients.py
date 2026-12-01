# Fichier : backend/app/api/v1/endpoints/patients.py

from fastapi import APIRouter

router = APIRouter(
    prefix="/patients.Replace('_', '-')",
    tags=["Patients"],
)
