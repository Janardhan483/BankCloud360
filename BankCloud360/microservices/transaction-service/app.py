from decimal import Decimal
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from common.db import SessionLocal
from common.models import Account, Transfer, LedgerEntry
from common.bootstrap import bootstrap

app = FastAPI(title="BankCloud360 Transaction API")
@app.on_event("startup")
def startup(): bootstrap()
class TransferRequest(BaseModel):
    from_account: int = Field(gt=0)
    to_account: int = Field(gt=0)
    amount: Decimal = Field(gt=0, decimal_places=2, max_digits=18)
@app.get("/health")
def health(): return {"status": "ok", "service": "transaction"}
@app.post("/transfers", status_code=201)
def transfer(payload: TransferRequest, idempotency_key: str = Header(min_length=1, max_length=120)):
    if payload.from_account == payload.to_account: raise HTTPException(400, "Accounts must differ")
    try:
        with SessionLocal.begin() as db:
            existing = db.scalar(select(Transfer).where(Transfer.idempotency_key == idempotency_key))
            if existing:
                if (existing.from_account, existing.to_account, existing.amount) != (payload.from_account, payload.to_account, payload.amount):
                    raise HTTPException(409, "Idempotency key reused with different payload")
                return {"transfer_id": existing.id, "status": "already_processed"}
            # PostgreSQL locks account rows until commit; SQLite is only used for basic unit tests.
            ids = sorted([payload.from_account, payload.to_account])
            accounts = db.scalars(select(Account).where(Account.id.in_(ids)).order_by(Account.id).with_for_update()).all()
            if len(accounts) != 2: raise HTTPException(404, "Account not found")
            lookup = {a.id: a for a in accounts}
            sender, receiver = lookup[payload.from_account], lookup[payload.to_account]
            if sender.balance < payload.amount: raise HTTPException(409, "Insufficient funds")
            sender.balance -= payload.amount
            receiver.balance += payload.amount
            t = Transfer(idempotency_key=idempotency_key, from_account=sender.id, to_account=receiver.id, amount=payload.amount)
            db.add(t); db.flush()
            db.add_all([LedgerEntry(transfer_id=t.id, account_id=sender.id, delta=-payload.amount), LedgerEntry(transfer_id=t.id, account_id=receiver.id, delta=payload.amount)])
            return {"transfer_id": t.id, "status": "completed"}
    except IntegrityError:
        raise HTTPException(409, "Concurrent idempotency conflict; retry with same key")
