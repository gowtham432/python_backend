from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user
import models, schemas

router = APIRouter(prefix="/customers", tags=["customers"])


def _enrich(customer: models.Customer) -> dict:
    """Attach latest financial + tier data to a customer dict."""
    latest_financial = (
        sorted(customer.financials, key=lambda f: f.recorded_at, reverse=True)[0]
        if customer.financials else None
    )
    latest_segment = (
        sorted(customer.segments, key=lambda s: s.classified_at, reverse=True)[0]
        if customer.segments else None
    )
    return {
        "id": customer.id,
        "full_name": customer.full_name,
        "email": customer.email,
        "phone": customer.phone,
        "account_number": customer.account_number,
        "account_type": customer.account_type,
        "is_active": customer.is_active,
        "balance": latest_financial.balance if latest_financial else None,
        "monthly_transactions": latest_financial.monthly_transactions if latest_financial else None,
        "current_tier": latest_segment.tier if latest_segment else None,
    }


@router.get("/")
def list_customers(
    tier: str = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    customers = db.query(models.Customer).filter(models.Customer.is_active == True).all()
    enriched = [_enrich(c) for c in customers]
    if tier:
        enriched = [c for c in enriched if c["current_tier"] == tier.lower()]
    return enriched


@router.post("/", response_model=schemas.CustomerOut)
def create_customer(
    payload: schemas.CustomerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    existing = db.query(models.Customer).filter(
        models.Customer.account_number == payload.account_number
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Account number already exists")

    customer = models.Customer(
        full_name=payload.full_name,
        email=payload.email,
        phone=payload.phone,
        account_number=payload.account_number,
        account_type=payload.account_type,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)

    financial = models.CustomerFinancial(
        customer_id=customer.id,
        balance=payload.balance,
        monthly_transactions=payload.monthly_transactions,
    )
    db.add(financial)
    db.commit()
    return _enrich(customer)


@router.get("/{customer_id}")
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    customer = db.query(models.Customer).filter(models.Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return _enrich(customer)


@router.delete("/{customer_id}")
def deactivate_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    customer = db.query(models.Customer).filter(models.Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    customer.is_active = False
    db.commit()
    return {"message": "Customer deactivated"}