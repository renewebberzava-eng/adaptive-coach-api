# app/routes/auth.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..models import User
from ..security import hash_password, verify_password, create_token
from ..deps import get_db

router = APIRouter()

class SignupReq(BaseModel):
    email: str
    password: str
    name: str | None = ""

class LoginReq(BaseModel):
    email: str
    password: str

@router.post("/signup")
def signup(req: SignupReq, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == req.email).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    u = User(email=req.email, password_hash=hash_password(req.password), display_name=req.name or "")
    db.add(u); db.commit(); db.refresh(u)
    token = create_token(str(u.id))
    return {"access_token": token}

@router.post("/login")
def login(req: LoginReq, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.email == req.email).first()
    if not u or not verify_password(req.password, u.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_token(str(u.id))
    return {"access_token": token}
