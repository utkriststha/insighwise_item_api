"""
Authentication middleware.
Requires a Bearer token in the Authorization header.
Any non-empty string is accepted (as per challenge spec).

TODO: Add proper JWT validation in production. - OAuth 2.0 with JWT - AWS Cognito, Okta etc.
TODO: Token caching - In-memory cache or Redis, Memcached, etc.
TODO: Add token expiry, scopes, and user identity extraction.

"""

import logging
from fastapi import Security, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

logger = logging.getLogger(__name__)

# HTTPBearer extracts the token from "Authorization: Bearer <token>" header
bearer_scheme = HTTPBearer()


def require_auth(credentials: HTTPAuthorizationCredentials = Security(bearer_scheme)) -> str:
    """
    FastAPI dependency. Injects into any route that needs authentication.
    Returns the token string so routes can use it if needed.
    """
    token = credentials.credentials
    if not token:
        logger.warning("Rejected request: empty bearer token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing bearer token",
        )
    logger.debug("Authenticated request with token: %s...", token[:8])
    return token
