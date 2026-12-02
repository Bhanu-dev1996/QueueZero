from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import async_session_factory, get_db
from app.models import Token
from app.realtime import channel_for_venue, subscribe, unsubscribe
from app.schemas import TokenPublicView, UpdateNotificationChannelRequest
from app.services import queue as queue_service

router = APIRouter(prefix="/tokens", tags=["tokens"])


@router.get("/{token_id}", response_model=TokenPublicView)
async def get_token(token_id: UUID, session: AsyncSession = Depends(get_db)) -> TokenPublicView:
    return await queue_service.build_token_public_view(session, token_id)


@router.post("/{token_id}/leave", response_model=TokenPublicView)
async def leave_queue(
    token_id: UUID,
    session: AsyncSession = Depends(get_db),
) -> TokenPublicView:
    return await queue_service.leave_queue(session, token_id)


@router.post("/{token_id}/rejoin", response_model=TokenPublicView, status_code=201)
async def rejoin_queue(
    token_id: UUID,
    session: AsyncSession = Depends(get_db),
) -> TokenPublicView:
    token = await queue_service.rejoin_queue(session, token_id)
    return await queue_service.build_token_public_view(session, token.id)


@router.patch("/{token_id}/notification-channel", response_model=TokenPublicView)
async def patch_notification_channel(
    token_id: UUID,
    body: UpdateNotificationChannelRequest,
    session: AsyncSession = Depends(get_db),
) -> TokenPublicView:
    return await queue_service.update_notification_channel(
        session, token_id, body.notification_channel
    )


@router.get("/{token_id}/stream")
async def stream_token(token_id: UUID, session: AsyncSession = Depends(get_db)) -> StreamingResponse:
    result = await session.execute(select(Token).where(Token.id == token_id))
    token = result.scalar_one_or_none()
    if token is None:
        from fastapi import HTTPException, status

        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Token not found")

    channel = channel_for_venue(token.venue_id)

    async def event_generator():
        queue = await subscribe(channel)
        try:
            async with async_session_factory() as stream_session:
                view = await queue_service.build_token_public_view(stream_session, token_id)
            yield f"event: token_state\ndata: {view.model_dump_json()}\n\n"
            while True:
                _ = await queue.get()
                async with async_session_factory() as stream_session:
                    view = await queue_service.build_token_public_view(stream_session, token_id)
                yield f"event: token_state\ndata: {view.model_dump_json()}\n\n"
        finally:
            await unsubscribe(channel, queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")