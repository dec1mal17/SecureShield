from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from auth import decode_token
from blacklist import is_blacklisted
from logger import log_unauthorized_access

security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials

    try:
        if is_blacklisted(token):
            raise HTTPException(status_code=403, detail="Token revoked")

        payload = decode_token(token)
        return payload

    except:
        raise HTTPException(status_code=403, detail="Invalid or expired token")


def require_role(role: str):
    def role_checker(user=Depends(get_current_user)):
        if user["role"] != role:
            log_unauthorized_access(user, role)
            raise HTTPException(status_code=403, detail="Forbidden")
        return user
    return role_checker