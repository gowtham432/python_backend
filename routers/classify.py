from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user
import models, schemas

router = APIRouter(prefix="/classify", tags=["classify"])


def _matches_rule(rule: models.SegmentationRule, balance: float, transactions: int) -> bool:
    """Check if a financial snapshot satisfies a rule's conditions."""
    if rule.min_balance is not None and balance < rule.min_balance:
        return False
    if rule.max_balance is not None and balance > rule.max_balance:
        return False
    if rule.min_transactions is not None and transactions < rule.min_transactions:
        return False
    if rule.max_transactions is not None and transactions > rule.max_transactions:
        return False
    return True


@router.post("/")
def classify_customers(
    payload: schemas.ClassifyRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # Load active rules ordered by priority (lower = higher precedence)
    rules = (
        db.query(models.SegmentationRule)
        .filter(models.SegmentationRule.is_active == True)
        .order_by(models.SegmentationRule.priority.asc())
        .all()
    )

    if not rules:
        return {"message": "No active rules found", "classified": 0}

    # Determine which customers to classify
    query = db.query(models.Customer).filter(models.Customer.is_active == True)
    if payload.customer_ids:
        query = query.filter(models.Customer.id.in_(payload.customer_ids))
    customers = query.all()

    classified_count = 0
    results = []

    for customer in customers:
        # Get latest financial snapshot
        if not customer.financials:
            continue
        latest = sorted(customer.financials, key=lambda f: f.recorded_at, reverse=True)[0]

        matched_tier = None
        matched_rule = None

        for rule in rules:
            if _matches_rule(rule, latest.balance, latest.monthly_transactions):
                matched_tier = rule.tier
                matched_rule = rule
                break  # First match wins (priority order)

        if matched_tier:
            segment = models.CustomerSegment(
                customer_id=customer.id,
                tier=matched_tier,
                rule_id=matched_rule.id,
                classification_source="auto",
                classified_by=None,
            )
            db.add(segment)
            classified_count += 1
            results.append({
                "customer_id": customer.id,
                "full_name": customer.full_name,
                "tier": matched_tier,
                "balance": latest.balance,
                "monthly_transactions": latest.monthly_transactions,
            })

    db.commit()
    return {"message": f"Classified {classified_count} customers", "results": results}