# app/routes/catalog.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..deps import get_db
from ..models import Course, Skill

router = APIRouter()

@router.get("/catalog")
def get_catalog(db: Session = Depends(get_db)):
    courses = db.query(Course).all()
    skills = db.query(Skill).all()
    return {
        "courses":[{"id":c.id,"title":c.title,"description":c.description} for c in courses],
        "skills":[{"id":s.id,"key":s.key,"name":s.name} for s in skills]
    }
