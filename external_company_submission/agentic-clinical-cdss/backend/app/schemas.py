from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=6)
    role: Optional[str] = "patient"


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ConsultRequest(BaseModel):
    patient_name: Optional[str] = "Anonymous"
    symptoms: str = Field(min_length=3)
    age: Optional[int] = None
    gender: Optional[str] = None
    allergies: Optional[List[str]] = []
    conditions: Optional[List[str]] = []
    current_medications: Optional[List[str]] = []
    lang: Optional[str] = "en"  # "en" | "ta" | "hi"


class ConsultationOut(BaseModel):
    id: int
    patient_name: str
    age: Optional[int]
    gender: Optional[str]
    symptoms: str
    predicted_disease: Optional[str]
    treatment: Optional[dict]
    triage: Optional[dict]
    drug_safety: Optional[dict]

    class Config:
        from_attributes = True
