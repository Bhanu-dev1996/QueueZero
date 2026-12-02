from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.deps import require_owner_auth
from app.schemas import CreateVenueRequest, UpdateVenueRequest, VenueOwnerInfo
from app.services import owner as owner_service

router = APIRouter(prefix="/owner", tags=["owner"])


@router.post("/venues", response_model=VenueOwnerInfo, status_code=201)
async def create_venue(
    body: CreateVenueRequest,
    session: AsyncSession = Depends(get_db),
    _: None = Depends(require_owner_auth),
) -> VenueOwnerInfo:
    return await owner_service.create_venue(session, body)


@router.patch("/venues/{slug}", response_model=VenueOwnerInfo)
async def update_venue(
    slug: str,
    body: UpdateVenueRequest,
    session: AsyncSession = Depends(get_db),
    _: None = Depends(require_owner_auth),
) -> VenueOwnerInfo:
    return await owner_service.update_venue(session, slug, body)


@router.get("/venues/{slug}", response_model=VenueOwnerInfo)
async def get_venue(
    slug: str,
    session: AsyncSession = Depends(get_db),
    _: None = Depends(require_owner_auth),
) -> VenueOwnerInfo:
    return await owner_service.venue_owner_info(session, slug)