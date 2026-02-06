from pydantic import BaseModel
from typing import Optional, List
from .models import Role, OrderStatus, StudentLevel, Discipline
from datetime import datetime

# Auth
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class UserLogin(BaseModel):
    username: str # email
    password: str

class UserCreate(BaseModel):
    email: str
    password: str
    role: Role = Role.CLIENT
    client_name: Optional[str] = None # Quick register helper

class UserOut(BaseModel):
    id: int
    email: str
    role: Role
    client_id: Optional[int]
    class Config:
        from_attributes = True

# Student
class StudentBase(BaseModel):
    first_name: str
    last_name: str
    birth_year: Optional[int] = None
    height_cm: int
    weight_kg: int
    shoe_mondo_or_eu: str
    level: StudentLevel
    discipline: Discipline
    notes: Optional[str] = None

class StudentCreate(StudentBase):
    pass

class StudentUpdate(StudentBase):
    pass

# Gear
class GearRecommendationOut(BaseModel):
    recommended_boot_size: str
    recommended_ski_length_cm: int
    recommended_pole_length_cm: int
    recommended_helmet_size: str
    confidence_score: float
    algo_version: str
    class Config:
        from_attributes = True

class GearActualUpdate(BaseModel):
    actual_boot_size: Optional[str] = None
    actual_ski_length_cm: Optional[int] = None
    actual_pole_length_cm: Optional[int] = None
    actual_helmet_size: Optional[str] = None

class GearActualOut(GearActualUpdate):
    updated_at: datetime
    class Config:
        from_attributes = True

class StudentOut(StudentBase):
    id: int
    gear_recommendation: Optional[GearRecommendationOut] = None
    gear_actual: Optional[GearActualOut] = None
    class Config:
        from_attributes = True

# Order
class OrderCreate(BaseModel):
    pass # Currently mostly implicit based on client

class OrderOut(BaseModel):
    id: int
    client_id: int
    status: OrderStatus
    created_at: datetime
    student_count: int = 0 # Computed field

    class Config:
        from_attributes = True

class ImportUrl(BaseModel):
    url: str

class RecommendationStatus(BaseModel):
    generated_count: int
    message: str
