# app/seed.py
import json
from sqlalchemy.orm import Session
from .db import SessionLocal, init_db
from .models import Skill, Item, Course

def run():
    init_db()
    db: Session = SessionLocal()
    if not db.query(Skill).filter(Skill.key=="algebra.basica").first():
        s = Skill(key="algebra.basica", name="Álgebra básica")
        db.add(s); db.commit(); db.refresh(s)
        items = [
            dict(stem={"text":"¿Cuánto es 2 + 3?"}, options=[{"label":"4","value":"4"},{"label":"5","value":"5"},{"label":"6","value":"6"}], solution={"answer":"5","feedback":"2+3=5."}, difficulty=-0.3),
            dict(stem={"text":"Resuelve: x + 4 = 9"}, options=[{"label":"3","value":"3"},{"label":"4","value":"4"},{"label":"5","value":"5"}], solution={"answer":"5","feedback":"x=9-4=5."}, difficulty=0.0),
            dict(stem={"text":"Si 3x=12, x vale…"}, options=[{"label":"2","value":"2"},{"label":"3","value":"3"},{"label":"4","value":"4"}], solution={"answer":"4","feedback":"3x=12⇒x=4."}, difficulty=0.5),
        ]
        for it in items:
            db.add(Item(skill_id=s.id, type="mcq", stem=json.dumps(it["stem"]), options=json.dumps(it["options"]), solution=json.dumps(it["solution"]), difficulty=it["difficulty"]))
        db.add(Course(title="Álgebra Essentials", description="Curso corto de álgebra básica"))
        db.commit()
    db.close()

if __name__ == "__main__":
    run()
