from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from auth import require_admin, get_current_user
import models, schemas

router = APIRouter(prefix="/rules", tags=["rules"])


@router.get("/")
def list_rules(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return db.query(models.SegmentationRule).order_by(
        models.SegmentationRule.priority.asc()
    ).all()


@router.post("/", response_model=schemas.RuleOut)
def create_rule(
    payload: schemas.RuleCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
):
    if payload.tier not in ("platinum", "gold", "silver"):
        raise HTTPException(status_code=400, detail="Invalid tier")
    rule = models.SegmentationRule(
        tier=payload.tier,
        min_balance=payload.min_balance,
        max_balance=payload.max_balance,
        min_transactions=payload.min_transactions,
        max_transactions=payload.max_transactions,
        priority=payload.priority,
        created_by=current_user.id,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


@router.put("/{rule_id}", response_model=schemas.RuleOut)
def update_rule(
    rule_id: int,
    payload: schemas.RuleCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
):
    rule = db.query(models.SegmentationRule).filter(models.SegmentationRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    rule.tier             = payload.tier
    rule.min_balance      = payload.min_balance
    rule.max_balance      = payload.max_balance
    rule.min_transactions = payload.min_transactions
    rule.max_transactions = payload.max_transactions
    rule.priority         = payload.priority
    db.commit()
    db.refresh(rule)
    return rule


@router.delete("/{rule_id}")
def delete_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
):
    rule = db.query(models.SegmentationRule).filter(models.SegmentationRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    rule.is_active = False
    db.commit()
    return {"message": "Rule deactivated"}