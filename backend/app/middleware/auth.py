"""JWT validation middleware."""

from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from jose import JWTError, jwt

from app.config import settings
from app.core.security import ALGORITHM


async def auth_middleware(request: Request, call_next):
    """Middleware to validate JWT on protected paths."""
    # Skip auth for health, docs, and auth endpoints
    public_paths = [
        "/api/v1/auth/login",
        "/api/v1/auth/register",
        "/api/v1/auth/refresh",
        "/health",
        "/docs",
        "/openapi.json",
        "/redoc",
    ]
    if request.url.path in public_paths or request.url.path.startswith(("/docs/", "/redoc/")):
        return await call_next(request)

    # For API routes, validate token
    if request.url.path.startswith("/api/"):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Not authenticated"},
            )
        try:
            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[ALGORITHM])
            request.state.user_id = payload.get("sub")
            request.state.company_id = payload.get("company_id")
            request.state.role = payload.get("role")
        except JWTError:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Invalid token"},
            )

    return await call_next(request)