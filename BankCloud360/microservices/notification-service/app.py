from fastapi import FastAPI
from pydantic import BaseModel, Field
app = FastAPI(title="BankCloud360 Notification API")
class Notice(BaseModel):
    account_id: int = Field(gt=0)
    message: str = Field(min_length=1, max_length=300)
@app.get("/health")
def health(): return {"status": "ok", "service": "notification"}
@app.post("/notifications", status_code=202)
def notify(payload: Notice):
    # Demo acknowledgment only. No SMS/email is sent and no durable queue is configured.
    return {"status": "accepted_demo_only", "account_id": payload.account_id}
