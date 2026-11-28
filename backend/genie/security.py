"""Single local admin, no anonymous API access, no arbitrary shell execution."""
import hmac
from fastapi import Header, HTTPException, status
from .config import token


def authenticate(x_genie_key: str | None = Header(default=None)):
    expected = token()
    if not expected or not x_genie_key or not hmac.compare_digest(x_genie_key, expected):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail='Genie access key required')
    return True
