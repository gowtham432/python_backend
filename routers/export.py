import csv
import io
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user
import models

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/csv")
def export_csv(
    tier: str = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    customers = db.query(models.Customer).filter(models.Customer.is_active == True).all()

    rows = []
    for customer in customers:
        latest_financial = (
            sorted(customer.financials, key=lambda f: f.recorded_at, reverse=True)[0]
            if customer.financials else None
        )
        latest_segment = (
            sorted(customer.segments, key=lambda s: s.classified_at, reverse=True)[0]
            if customer.segments else None
        )
        current_tier = latest_segment.tier if latest_segment else "Unclassified"

        if tier and current_tier != tier.lower():
            continue

        rows.append({
            "Customer ID":          customer.id,
            "Full Name":            customer.full_name,
            "Email":                customer.email or "",
            "Phone":                customer.phone or "",
            "Account Number":       customer.account_number,
            "Account Type":         customer.account_type,
            "Balance":              latest_financial.balance if latest_financial else "",
            "Monthly Transactions": latest_financial.monthly_transactions if latest_financial else "",
            "Tier":                 current_tier,
            "Classified At":        latest_segment.classified_at if latest_segment else "",
        })

    output = io.StringIO()
    if rows:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    else:
        output.write("No data found")

    output.seek(0)
    filename = f"customer_segments{'_' + tier if tier else ''}.csv"

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )