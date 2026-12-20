from decimal import Decimal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from common.db import SessionLocal
from common.models import Account, Customer
from common.bootstrap import bootstrap

app = FastAPI(title="BankCloud360 Account API")
@app.on_event("startup")
def startup(): bootstrap()
class NewAccount(BaseModel):
    customer_id: int = Field(gt=0)
    opening_balance: Decimal = Field(ge=0, decimal_places=2, max_digits=18)
@app.get("/health")
def health(): return {"status": "ok", "service": "account"}
@app.post("/accounts", status_code=201)
def create_account(payload: NewAccount):
    with SessionLocal.begin() as db:
        if not db.get(Customer, payload.customer_id): raise HTTPException(404, "Customer not found")
        a = Account(customer_id=payload.customer_id, balance=payload.opening_balance)
        db.add(a); db.flush()
        return {"id": a.id, "balance": str(a.balance)}
@app.get("/accounts/{account_id}")
def get_account(account_id: int):
    with SessionLocal() as db:
        a = db.get(Account, account_id)
        if not a: raise HTTPException(404, "Account not found")
        return {"id": a.id, "customer_id": a.customer_id, "balance": str(a.balance)}
