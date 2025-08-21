# app/routes/activity.py
from datetime import date
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..deps import get_db, get_current_user_id
from ..models import User

router = APIRouter()

class PingReq(BaseModel):
    local_date: date

@router.post("/ping")
def activity_ping(req: PingReq, db: Session = Depends(get_db), user_id: int = Depends(get_current_user_id)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        return {"error":"user not found"}
    counted_today = (u.last_active_local_date == req.local_date)
    if not counted_today:
        if u.last_active_local_date is None:
            u.current_streak = 1
        else:
            delta = (req.local_date - u.last_active_local_date).days
            if delta == 1:
                u.current_streak += 1
            elif delta > 1:
                u.current_streak = 1
        u.longest_streak = max(u.longest_streak or 0, u.current_streak or 0)
        u.last_active_local_date = req.local_date
        db.add(u); db.commit()
    return {"current_streak": u.current_streak, "longest_streak": u.longest_streak, "counted_today": counted_today}
