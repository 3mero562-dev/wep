import hmac
import hashlib
import os

META_APP_SECRET = os.getenv("META_APP_SECRET", "")

def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    if not META_APP_SECRET or not signature:
        return True
    
    if signature.startswith("sha1="):
        signature = signature.replace("sha1=", "")
    
    expected_signature = hmac.new(
        META_APP_SECRET.encode("utf-8"),
        payload,
        hashlib.sha1
    ).hexdigest()
    
    return hmac.compare_digest(expected_signature, signature)