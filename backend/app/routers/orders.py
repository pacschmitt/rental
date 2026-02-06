from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Order, Student, GearRecommendation, GearActual, OrderStatus, Client, ImportJob
from ..schemas import OrderOut, OrderCreate, StudentCreate, StudentOut, RecommendationStatus, GearActualUpdate
from ..auth import get_current_user
from ..algo import calculate_gear

router = APIRouter()

@router.get("/", response_model=List[OrderOut])
def get_orders(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    if current_user.role == "ADMIN":
        orders = db.query(Order).all()
    else:
        # User -> Client -> Orders
        if not current_user.client_id:
            return []
        orders = db.query(Order).filter(Order.client_id == current_user.client_id).all()

    # Enrich with count (hack for MVP, ideally assume loaded)
    for o in orders:
        o.student_count = db.query(Student).filter(Student.order_id == o.id).count()
    return orders

@router.post("/", response_model=OrderOut)
def create_order(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    if not current_user.client_id and current_user.role != "ADMIN":
        raise HTTPException(400, "User must be attached to a client")

    # If admin, for now just attach to first client or fail (MVP logic)
    client_id = current_user.client_id
    if not client_id and current_user.role == "ADMIN":
        # Just grab first client for test
        client = db.query(Client).first()
        if client: client_id = client.id
        else: raise HTTPException(400, "No clients exist")

    new_order = Order(client_id=client_id, status=OrderStatus.DRAFT)
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    new_order.student_count = 0
    return new_order

@router.get("/{order_id}/students", response_model=List[StudentOut])
def get_students(order_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return db.query(Student).filter(Student.order_id == order_id).all()

@router.post("/{order_id}/students", response_model=StudentOut)
def add_student(order_id: int, student: StudentCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    db_student = Student(**student.model_dump(), order_id=order_id)
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

@router.post("/{order_id}/calculate", response_model=RecommendationStatus)
def calculate_recommendations(order_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    students = db.query(Student).filter(Student.order_id == order_id).all()
    count = 0
    for s in students:
        if db.query(GearActual).filter(GearActual.student_id == s.id).first():
            # Already has actual data, skip unless forced (feature req)
            # For MVP, we overwrite reco but keep actual
            pass

        # Delete old reco
        db.query(GearRecommendation).filter(GearRecommendation.student_id == s.id).delete()

        reco_data = calculate_gear(s.height_cm, s.weight_kg, s.shoe_mondo_or_eu, s.level, s.discipline, s.birth_year)

        reco = GearRecommendation(
            student_id=s.id,
            **reco_data
        )
        db.add(reco)
        count += 1

    db.commit()
    return {"generated_count": count, "message": "Calculated successfully"}

@router.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    student = db.query(Student).get(student_id) # Using get for simplicity in this version logic
    if not student: raise HTTPException(404, "Student not found")

    # Check perms via Order
    order = db.query(Order).get(student.order_id)
    if current_user.role != "ADMIN" and order.client_id != current_user.client_id:
        raise HTTPException(403, "Not allowed")

    db.query(GearRecommendation).filter(GearRecommendation.student_id == student_id).delete()
    db.query(GearActual).filter(GearActual.student_id == student_id).delete()
    db.delete(student)
    db.commit()
    return {"message": "Deleted"}

@router.put("/students/{student_id}", response_model=StudentOut)
def update_student(student_id: int, student_data: StudentCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    student = db.query(Student).get(student_id)
    if not student: raise HTTPException(404, "Student not found")

    # Check perms
    order = db.query(Order).get(student.order_id)
    if current_user.role != "ADMIN" and order.client_id != current_user.client_id:
        raise HTTPException(403, "Not allowed")

    # Update fields
    for k, v in student_data.model_dump().items():
        setattr(student, k, v)

    db.commit()
    db.refresh(student)
    return student

@router.delete("/{order_id}")
def delete_order(order_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")

    if current_user.role != "ADMIN" and order.client_id != current_user.client_id:
        raise HTTPException(403, "Not allowed")

    # Manual cascade delete for MVP (SQLite/No-Migration scenario)
    students = db.query(Student).filter(Student.order_id == order_id).all()
    for s in students:
        db.query(GearRecommendation).filter(GearRecommendation.student_id == s.id).delete()
        db.query(GearActual).filter(GearActual.student_id == s.id).delete()
        db.delete(s)

    db.query(ImportJob).filter(ImportJob.order_id == order_id).delete()

    db.delete(order)
    db.commit()
    return {"message": "Order deleted"}

@router.put("/students/{student_id}/actual", response_model=StudentOut)
def update_actual_gear(student_id: int, gear: GearActualUpdate, db: Session = Depends(get_db)):
    # Upsert logic
    actual = db.query(GearActual).filter(GearActual.student_id == student_id).first()
    if not actual:
        actual = GearActual(student_id=student_id)
        db.add(actual)

    if gear.actual_boot_size is not None: actual.actual_boot_size = gear.actual_boot_size
    if gear.actual_helmet_size is not None: actual.actual_helmet_size = gear.actual_helmet_size
    if gear.actual_ski_length_cm is not None: actual.actual_ski_length_cm = gear.actual_ski_length_cm
    if gear.actual_pole_length_cm is not None: actual.actual_pole_length_cm = gear.actual_pole_length_cm

    db.commit()
    return db.query(Student).get(student_id)
