from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, UniqueConstraint
from .db import Base
class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
class Account(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    balance = Column(Numeric(18, 2), nullable=False, default=0)
class Transfer(Base):
    __tablename__ = "transfers"
    id = Column(Integer, primary_key=True)
    idempotency_key = Column(String(120), unique=True, nullable=False)
    from_account = Column(Integer, nullable=False)
    to_account = Column(Integer, nullable=False)
    amount = Column(Numeric(18, 2), nullable=False)
class LedgerEntry(Base):
    __tablename__ = "ledger_entries"
    id = Column(Integer, primary_key=True)
    transfer_id = Column(Integer, ForeignKey("transfers.id"), nullable=False)
    account_id = Column(Integer, nullable=False)
    delta = Column(Numeric(18, 2), nullable=False)
