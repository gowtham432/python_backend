from pydantic import BaseModel
from typing import Optional


# ── Auth ──────────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    username: str


# ── Users ─────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    username: str
    password: str
    role: str  # admin | branch_manager

class UserOut(BaseModel):
    id: int
    username: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True


# ── Segmentation Rules ────────────────────────────────────────────────────────

class RuleCreate(BaseModel):
    tier: str
    min_balance: Optional[float] = None
    max_balance: Optional[float] = None
    min_transactions: Optional[int] = None
    max_transactions: Optional[int] = None
    priority: int

class RuleOut(BaseModel):
    id: int
    tier: str
    min_balance: Optional[float]
    max_balance: Optional[float]
    min_transactions: Optional[int]
    max_transactions: Optional[int]
    priority: int
    is_active: bool
    created_by: int

    class Config:
        from_attributes = True


# ── Customers ─────────────────────────────────────────────────────────────────

class CustomerCreate(BaseModel):
    full_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    account_number: str
    account_type: str  # savings | current | fixed
    balance: float
    monthly_transactions: int

class CustomerOut(BaseModel):
    id: int
    full_name: str
    email: Optional[str]
    phone: Optional[str]
    account_number: str
    account_type: str
    is_active: bool
    current_tier: Optional[str] = None
    balance: Optional[float] = None
    monthly_transactions: Optional[int] = None

    class Config:
        from_attributes = True


# ── Classification ────────────────────────────────────────────────────────────

class ClassifyRequest(BaseModel):
    customer_ids: Optional[list[int]] = None  # None = classify all