import importlib.util
import os
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "microservices"))
from common import db
from common.models import Customer, Account, Transfer, LedgerEntry

# Use an isolated on-disk SQLite DB for smoke tests, not real banking concurrency verification.
def load(name):
    path = ROOT / "microservices" / name / "app.py"
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def test_bank_flow(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False})
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    monkeypatch.setattr(db, "engine", engine)
    monkeypatch.setattr(db, "SessionLocal", factory)
    from common import bootstrap
    monkeypatch.setattr(bootstrap, "engine", engine)
    for name in ("customer-service", "account-service", "transaction-service"):
        mod = load(name)
        monkeypatch.setattr(mod, "SessionLocal", factory)
        with TestClient(mod.app) as client:
            if name == "customer-service":
                r = client.post("/customers", json={"name": "Demo"}); assert r.status_code == 201
            if name == "account-service":
                for balance in ("100.00", "50.00"):
                    r = client.post("/accounts", json={"customer_id": 1, "opening_balance": balance}); assert r.status_code == 201
            if name == "transaction-service":
                body = {"from_account": 1, "to_account": 2, "amount": "10.00"}
                headers = {"Idempotency-Key": "unit-test-1"}
                assert client.post("/transfers", json=body, headers=headers).status_code == 201
                assert client.post("/transfers", json=body, headers=headers).json()["status"] == "already_processed"
                assert client.post("/transfers", json={**body, "amount": "11.00"}, headers=headers).status_code == 409
                assert client.post("/transfers", json={**body, "amount": "999.00"}, headers={"Idempotency-Key": "unit-test-2"}).status_code == 409
    with factory() as session:
        assert str(session.get(Account, 1).balance) == "90.00"
        assert str(session.get(Account, 2).balance) == "60.00"
        assert session.query(LedgerEntry).count() == 2
