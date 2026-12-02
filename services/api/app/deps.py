from fastapi import Header, HTTPException, status

from app.config import settings


async def require_reception_auth(
    x_reception_key: str | None = Header(default=None, alias="X-Reception-Key"),
) -> None:
    """When RECEPTION_API_KEY is set, desk routes require the header."""
    if not settings.reception_api_key:
        return
    if x_reception_key != settings.reception_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing reception API key",
        )


async def require_owner_auth(
    x_owner_key: str | None = Header(default=None, alias="X-Owner-Key"),
) -> None:
    """When OWNER_API_KEY is set, owner routes require the header."""
    if not settings.owner_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Owner setup is not configured (OWNER_API_KEY)",
        )
    if x_owner_key != settings.owner_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing owner API key",
        )