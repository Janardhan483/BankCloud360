from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from common.db import SessionLocal
from common.models import Customer
from common.bootstrap import bootstrap

app = FastAPI(title="BankCloud360 Customer API")
@app.on_event("startup")
def startup(): bootstrap()
class NewCustomer(BaseModel):
    name: str = Field(min_length=1, max_length=120)
@app.get("/health")
def health(): return {"status": "ok", "service": "customer"}
@app.post("/customers", status_code=201)
def create_customer(payload: NewCustomer):
    with SessionLocal.begin() as db:
        c = Customer(name=payload.name)
        db.add(c)
        db.flush()
        return {"id": c.id, "name": c.name}
@app.get("/customers/{customer_id}")
def get_customer(customer_id: int):
    with SessionLocal() as db:
        c = db.get(Customer, customer_id)
        if not c: raise HTTPException(404, "Customer not found")
        return {"id": c.id, "name": c.name}
