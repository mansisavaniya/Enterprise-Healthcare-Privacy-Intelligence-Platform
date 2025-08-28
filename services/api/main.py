
from fastapi import FastAPI, Body, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any
import uuid
from libs.privacy.redaction import Redactor
from libs.privacy.pseudonym import Pseudonymizer
from libs.privacy.dp import PrivacyBudget, laplace_noise
from libs.privacy.audit import AuditLogger
import services.api.config as cfg

app = FastAPI(title="Enterprise Healthcare Privacy Intelligence API", version="0.1.0")
@app.get("/")
def root():
    return {
        "message": "Enterprise Healthcare Privacy Intelligence API is running 🚀",
        "docs": "/docs",
        "health": "/health"
    }

redactor = Redactor(thresholds={"NAME": 0.80, "INSURANCE": 0.85, "NPI": 0.90})
pseud = Pseudonymizer(cfg.HMAC_SECRET, tenant_id=cfg.TENANT_ID)
budget = PrivacyBudget(epsilon=cfg.DP_EPSILON_START)
audit = AuditLogger(cfg.AUDIT_PATH)

class RedactRequest(BaseModel):
    text: str = Field(..., description="Input text or report body")
    explain: bool = True
    epsilon_cost: float = 0.01

class RedactResponse(BaseModel):
    redacted_text: str
    decisions: List[Dict[str, Any]] = []

class PseudonymizeRequest(BaseModel):
    entity_type: str
    values: List[str]

class BudgetResponse(BaseModel):
    epsilon_remaining: float
    delta: float

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/privacy/budget", response_model=BudgetResponse)
def get_budget():
    return BudgetResponse(epsilon_remaining=budget.epsilon, delta=budget.delta)

@app.post("/redact", response_model=RedactResponse)
def redact(req: RedactRequest):
    if not budget.spend(req.epsilon_cost):
        raise HTTPException(status_code=429, detail="Privacy budget exhausted")
    rr = redactor.redact(req.text, explain=req.explain)
    tenant = cfg.TENANT_ID
    uid = str(uuid.uuid4())
    audit.log_redaction(tenant, uid, rr.decisions)
    return RedactResponse(redacted_text=rr.text, decisions=[d.__dict__ for d in rr.decisions])

@app.post("/pseudonymize")
def pseudonymize(req: PseudonymizeRequest):
    out = [pseud.pseudonymize(req.entity_type, v) for v in req.values]
    return {"pseudonyms": out}

@app.post("/stats/mean_with_dp")
def mean_with_dp(values: List[float] = Body(...), epsilon: float = 0.1):
    if epsilon <= 0:
        raise HTTPException(400, "epsilon must be > 0")
    if not budget.spend(epsilon):
        raise HTTPException(429, "Privacy budget exhausted")
    if not values:
        raise HTTPException(400, "values required")
    mean = sum(values) / len(values)
    noisy = mean + laplace_noise(1.0/epsilon)
    return {"mean": mean, "noisy_mean": noisy, "epsilon_spent": epsilon}
