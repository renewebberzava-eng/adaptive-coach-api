# app/routes/practice.py
import json, math, random
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..deps import get_db, get_current_user_id
from ..models import Item, Skill, Attempt

router = APIRouter()

TARGET = { "easy": 0.75, "medium": 0.60, "hard": 0.40 }
S = 4.0
K = 0.08

class NextReq(BaseModel):
    skill_key: str
    difficulty: str  # easy|medium|hard

class AttemptReq(BaseModel):
    item_id: int
    answer: str

@router.post("/next")
def practice_next(req: NextReq, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    # theta mock: stored in Attempt history -> simple correctness rate estimate
    theta = 0.0
    skill = db.query(Skill).filter(Skill.key == req.skill_key).first()
    if not skill:
        return {"error": "skill not found"}
    target_p = TARGET.get(req.difficulty, 0.6)
    beta_star = theta + S * math.log10((1 - target_p) / target_p)
    items = db.query(Item).filter(Item.skill_id == skill.id).all()
    if not items:
        return {"error":"no items"}
    # pick nearest by |difficulty - beta_star|
    chosen = min(items, key=lambda it: abs((it.difficulty or 0.0) - beta_star))
    payload = {
        "id": chosen.id,
        "type": chosen.type,
        "stem": json.loads(chosen.stem),
        "options": json.loads(chosen.options) if chosen.options else None,
        "skill_key": req.skill_key
    }
    return payload

@router.post("/attempt")
def practice_attempt(req: AttemptReq, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    item = db.query(Item).filter(Item.id == req.item_id).first()
    if not item:
        return {"error":"item not found"}
    sol = json.loads(item.solution) if item.solution else {}
    correct = str(req.answer).strip() == str(sol.get("answer"))
    att = Attempt(user_id=user_id, item_id=item.id, is_correct=bool(correct))
    db.add(att); db.commit()
    return {"correct": bool(correct), "feedback": sol.get("feedback",""), "theta_after": 0.0}
