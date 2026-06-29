import hmac
import hashlib
import time
import re
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

SECRET_KEY = "talentbridge_super_secret_vibe_key"
SECURITY_SCHEME = HTTPBearer()

# Password Hashing using PBKDF2 (Secure, Standard, Zero-dependency)
def hash_password(password: str) -> str:
    # PBKDF2 with SHA256
    salt = b"talent_salt_123"
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000)
    return hashed.hex()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hash_password(plain_password) == hashed_password

# JWT-style Secure Signed Tokens (Zero-dependency HMAC-SHA256)
def create_access_token(user_id: int, role: str) -> str:
    # Payload format: id:role:expiry
    expiry = int(time.time()) + 86400  # 24 hours expiry
    payload = f"{user_id}:{role}:{expiry}"
    signature = hmac.new(
        SECRET_KEY.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()
    return f"{payload}:{signature}"

def decode_access_token(token: str) -> dict:
    try:
        parts = token.split(":")
        if len(parts) != 4:
            return None
        user_id_str, role, expiry_str, signature = parts
        payload = f"{user_id_str}:{role}:{expiry_str}"
        
        # Verify Signature
        expected_signature = hmac.new(
            SECRET_KEY.encode("utf-8"),
            payload.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        
        if not hmac.compare_digest(signature, expected_signature):
            return None
            
        # Check Expiry
        if int(expiry_str) < time.time():
            return None
            
        return {
            "user_id": int(user_id_str),
            "role": role
        }
    except Exception:
        return None

# Dependency to verify token and extract user
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(SECURITY_SCHEME)):
    token = credentials.credentials
    user_data = decode_access_token(token)
    if not user_data:
        raise HTTPException(status_code=401, detail="Invalid token or expired session")
    return user_data

# Dependency for Student-only routes
def require_student(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "student":
        raise HTTPException(status_code=403, detail="Access forbidden: Students only")
    return current_user

# Dependency for Recruiter-only routes
def require_recruiter(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "recruiter":
        raise HTTPException(status_code=403, detail="Access forbidden: Recruiters only")
    return current_user

# LLM Prompt Injection & Content Sanitizer (Kaggle Security Feature)
def sanitize_llm_input(text: str) -> str:
    if not text:
        return ""
        
    # Pattern check for injection keywords (case-insensitive)
    injection_patterns = [
        r"ignore\s+previous\s+instructions",
        r"system\s+override",
        r"you\s+must\s+now\s+act\s+as",
        r"forget\s+what\s+was\s+said",
        r"new\s+rule:",
    ]
    
    sanitized = text
    for pattern in injection_patterns:
        if re.search(pattern, sanitized, re.IGNORECASE):
            # Strip out offending instructions or throw an error
            sanitized = re.sub(pattern, "[REDACTED SECURITY THREAT]", sanitized, flags=re.IGNORECASE)
            
    # Remove potentially hazardous symbols or formats
    sanitized = sanitized.replace("<<<", "").replace(">>>", "")
    return sanitized
