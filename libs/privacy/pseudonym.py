
import hmac, hashlib, base64

class Pseudonymizer:
    def __init__(self, raw_secret: str, tenant_id: str = "default"):
        parts = raw_secret.split(":", 1)
        if len(parts) == 2:
            self.version, key_b64 = parts
            self.secret = base64.b64decode(key_b64)
        else:
            self.version = "v1"
            self.secret = raw_secret.encode("utf-8")
        self.tenant = tenant_id

    def _tag(self, entity_type: str, value: str) -> str:
        msg = f"{self.version}|{self.tenant}|{entity_type}|{value}".encode("utf-8")
        digest = hmac.new(self.secret, msg, hashlib.sha256).digest()
        token = base64.urlsafe_b64encode(digest)[:16].decode("ascii")
        return f"psn_{token}"

    def pseudonymize(self, entity_type: str, value: str) -> str:
        return self._tag(entity_type, value)
