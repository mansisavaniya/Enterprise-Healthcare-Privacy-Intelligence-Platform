
import json, time

class AuditLogger:
    def __init__(self, path: str = "/tmp/ehpip_audit.log"):
        self.path = path
    def log_redaction(self, tenant: str, uid: str, decisions):
        event = {
            "ts": time.time(),
            "tenant": tenant,
            "type": "redaction",
            "user_id": uid,
            "decisions": [d if isinstance(d, dict) else d.__dict__ for d in decisions]
        }
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")
