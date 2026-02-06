from sqlalchemy import Column, Integer, String, Enum, Float, ForeignKey, DateTime, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import Base

class Role(str, enum.Enum):
    CLIENT = "CLIENT"
    ADMIN = "ADMIN"

class OrderStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    READY = "READY"

class StudentLevel(str, enum.Enum):
    BEGINNER = "BEGINNER"
    INTERMEDIATE = "INTERMEDIATE"
    ADVANCED = "ADVANCED"

class Discipline(str, enum.Enum):
    SKI = "SKI"
    SNOWBOARD = "SNOWBOARD"

class ImportSourceType(str, enum.Enum):
    XLSX = "XLSX"
    CSV = "CSV"
    GSHEET = "GSHEET"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(Enum(Role), default=Role.CLIENT)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=True) # If user is a client rep

    client = relationship("Client", back_populates="users")

class Client(Base):
    __tablename__ = "clients"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)
    contact_email = Column(String)

    users = relationship("User", back_populates="client")
    orders = relationship("Order", back_populates="client")

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"))
    status = Column(Enum(OrderStatus), default=OrderStatus.DRAFT)
    created_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("Client", back_populates="orders")
    students = relationship("Student", back_populates="order")
    import_jobs = relationship("ImportJob", back_populates="order")

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    first_name = Column(String)
    last_name = Column(String)
    birth_year = Column(Integer, nullable=True)
    height_cm = Column(Integer)
    weight_kg = Column(Integer)
    shoe_mondo_or_eu = Column(String) # Can store "42" or "26.5"
    level = Column(Enum(StudentLevel), default=StudentLevel.BEGINNER)
    discipline = Column(Enum(Discipline), default=Discipline.SKI)
    notes = Column(Text, nullable=True)

    order = relationship("Order", back_populates="students")
    gear_recommendation = relationship("GearRecommendation", uselist=False, back_populates="student")
    gear_actual = relationship("GearActual", uselist=False, back_populates="student")

class GearRecommendation(Base):
    __tablename__ = "gear_recommendations"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), unique=True)

    recommended_boot_size = Column(String)
    recommended_ski_length_cm = Column(Integer)
    recommended_pole_length_cm = Column(Integer)
    recommended_helmet_size = Column(String)
    confidence_score = Column(Float)
    algo_version = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    student = relationship("Student", back_populates="gear_recommendation")

class GearActual(Base):
    __tablename__ = "gear_actuals"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), unique=True)

    actual_boot_size = Column(String, nullable=True)
    actual_ski_length_cm = Column(Integer, nullable=True)
    actual_pole_length_cm = Column(Integer, nullable=True)
    actual_helmet_size = Column(String, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    student = relationship("Student", back_populates="gear_actual")

class ImportJob(Base):
    __tablename__ = "import_jobs"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    source_type = Column(Enum(ImportSourceType))
    filename_or_url = Column(String)
    status = Column(String) # PENDING, COMPLETED, FAILED
    report_json = Column(Text, nullable=True) # JSON string of results
    created_at = Column(DateTime, default=datetime.utcnow)

    order = relationship("Order", back_populates="import_jobs")
