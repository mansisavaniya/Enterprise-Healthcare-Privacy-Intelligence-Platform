
import os
from libs.privacy.redaction import Redactor

TENANT = os.getenv("TENANT_ID", "tenant_demo")

def process_record(record: dict):
    red = Redactor()
    rr = red.redact(record.get("text",""))
    return {"tenant": TENANT, "redacted_text": rr.text, "n_decisions": len(rr.decisions)}

if __name__ == "__main__":
    demo = {"text": "Patient John Doe visited on 03/15/1987. Phone (415) 555-1212."}
    print(process_record(demo))
