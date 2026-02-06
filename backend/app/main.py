from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from .database import engine, Base, get_db
from . import models, schemas, auth
from .routers import orders, import_ops

# Create Tables (Simple MVP approach instead of alembic run inside container)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Rental Gear API")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(orders.router, prefix="/api/orders", tags=["orders"])
app.include_router(import_ops.router, prefix="/api/orders", tags=["imports"])

@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/me", response_model=schemas.UserOut)
async def read_users_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

# Startup script to populate data
@app.on_event("startup")
def startup_populate():
    db = next(get_db())
    if not db.query(models.User).filter(models.User.email == "admin@rental.com").first():
        print("SEEDING DATA...")
        # Create Admin
        admin = models.User(
            email="admin@rental.com",
            password_hash=auth.get_password_hash("admin"),
            role=models.Role.ADMIN
        )
        db.add(admin)

        # Create Client
        c1 = models.Client(name="Ski School ValTho", contact_email="contact@valtho.com")
        db.add(c1)
        db.commit()
        db.refresh(c1)

        import random
        # Create Client User
        client_user = models.User(
            email="client@valtho.com",
            password_hash=auth.get_password_hash("client"),
            role=models.Role.CLIENT,
            client_id=c1.id
        )
        db.add(client_user)
        db.commit()
        print("SEEDING COMPLETE. Admin: admin@rental.com/admin, Client: client@valtho.com/client")

@app.get("/")
def read_root():
    return {"msg": "Rental API Ready"}
