from sqlalchemy import Column, Integer, String, Float, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True)
    username      = Column(String(50), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    role          = Column(String(20), nullable=False)  # admin | branch_manager
    is_active     = Column(Boolean, default=True)
    created_at    = Column(String, default="datetime('now')")

    rules    = relationship("SegmentationRule", back_populates="creator")
    segments = relationship("CustomerSegment", back_populates="classifier")


class SegmentationRule(Base):
    __tablename__ = "segmentation_rules"

    id                = Column(Integer, primary_key=True, index=True)
    tier              = Column(String(20), nullable=False)   # platinum | gold | silver
    min_balance       = Column(Float, nullable=True)
    max_balance       = Column(Float, nullable=True)
    min_transactions  = Column(Integer, nullable=True)
    max_transactions  = Column(Integer, nullable=True)
    priority          = Column(Integer, nullable=False)
    is_active         = Column(Boolean, default=True)
    created_by        = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at        = Column(String, default="datetime('now')")
    updated_at        = Column(String, nullable=True)

    creator  = relationship("User", back_populates="rules")
    segments = relationship("CustomerSegment", back_populates="rule")


class Customer(Base):
    __tablename__ = "customers"

    id             = Column(Integer, primary_key=True, index=True)
    full_name      = Column(String(100), nullable=False)
    email          = Column(String(100), unique=True, nullable=True)
    phone          = Column(String(20), nullable=True)
    account_number = Column(String(30), unique=True, nullable=False)
    account_type   = Column(String(20), nullable=False)  # savings | current | fixed
    is_active      = Column(Boolean, default=True)
    created_at     = Column(String, default="datetime('now')")

    financials = relationship("CustomerFinancial", back_populates="customer")
    segments   = relationship("CustomerSegment", back_populates="customer")


class CustomerFinancial(Base):
    __tablename__ = "customer_financials"

    id                   = Column(Integer, primary_key=True, index=True)
    customer_id          = Column(Integer, ForeignKey("customers.id"), nullable=False)
    balance              = Column(Float, nullable=False)
    monthly_transactions = Column(Integer, nullable=False)
    recorded_at          = Column(String, default="datetime('now')")

    customer = relationship("Customer", back_populates="financials")


class CustomerSegment(Base):
    __tablename__ = "customer_segments"

    id                    = Column(Integer, primary_key=True, index=True)
    customer_id           = Column(Integer, ForeignKey("customers.id"), nullable=False)
    tier                  = Column(String(20), nullable=False)
    rule_id               = Column(Integer, ForeignKey("segmentation_rules.id"), nullable=True)
    classified_at         = Column(String, default="datetime('now')")
    classification_source = Column(String(10), nullable=False)  # auto | manual
    classified_by         = Column(Integer, ForeignKey("users.id"), nullable=True)
    notes                 = Column(Text, nullable=True)

    customer   = relationship("Customer", back_populates="segments")
    rule       = relationship("SegmentationRule", back_populates="segments")
    classifier = relationship("User", back_populates="segments")