
import os
HMAC_SECRET = os.getenv("HMAC_SECRET", "dev-secret-change-me")
TENANT_ID = os.getenv("TENANT_ID", "tenant_demo")
DP_EPSILON_START = float(os.getenv("DP_EPSILON_START", "3.0"))
REDIS_URL = os.getenv("REDIS_URL", "")
DATABASE_URL = os.getenv("DATABASE_URL", "")
AUDIT_PATH = os.getenv("AUDIT_PATH", "/tmp/ehpip_audit.log")
