from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import async_session_factory, get_db
from app.deps import require_reception_auth
from app.realtime import channel_for_venue, subscribe, unsubscribe
from app.config import settings
from app.schemas import (
    JoinQueueRequest,
    QueueActionResponse,
    QueueBoardState,
    TokenPublicView,
    UndoHint,
    VenuePublicInfo,
    VenueQrKitInfo,
)
from app.services import queue as queue_service

router = APIRouter(prefix="/venues", tags=["venues"])


def _action_response(board: QueueBoardState, undo_label: str) -> QueueActionResponse:
    return QueueActionResponse(
        board=board,
        undo=UndoHint(label=undo_label),
    )


@router.get("/{slug}", response_model=VenuePublicInfo)
async def get_venue(slug: str, session: AsyncSession = Depends(get_db)) -> VenuePublicInfo:
    return await queue_service.venue_info(session, slug)


@router.get("/{slug}/qr-kit", response_model=VenueQrKitInfo)
async def qr_kit_info(slug: str, session: AsyncSession = Depends(get_db)) -> VenueQrKitInfo:
    venue = await queue_service.venue_info(session, slug)
    base = settings.customer_web_base_url.rstrip("/")
    path = f"/q/{slug}"
    return VenueQrKitInfo(
        slug=venue.slug,
        name=venue.name,
        join_path=path,
        join_url=f"{base}{path}",
    )


@router.post("/{slug}/join", response_model=TokenPublicView, status_code=201)
async def join_queue(
    slug: str,
    body: JoinQueueRequest,
    session: AsyncSession = Depends(get_db),
) -> TokenPublicView:
    token = await queue_service.join_queue(session, slug, body)
    return await queue_service.build_token_public_view(session, token.id)


@router.get("/{slug}/board", response_model=QueueBoardState)
async def reception_board(
    slug: str,
    session: AsyncSession = Depends(get_db),
    _: None = Depends(require_reception_auth),
) -> QueueBoardState:
    return await queue_service.load_board(session, slug)


@router.post("/{slug}/actions/call-next", response_model=QueueActionResponse)
async def call_next(
    slug: str,
    session: AsyncSession = Depends(get_db),
    _: None = Depends(require_reception_auth),
) -> QueueActionResponse:
    board, label = await queue_service.call_next(session, slug)
    return _action_response(board, label)


@router.post("/{slug}/actions/done", response_model=QueueActionResponse)
async def mark_done(
    slug: str,
    session: AsyncSession = Depends(get_db),
    _: None = Depends(require_reception_auth),
) -> QueueActionResponse:
    board, label = await queue_service.mark_done(session, slug)
    return _action_response(board, label)


@router.post("/{slug}/actions/no-show", response_model=QueueActionResponse)
async def mark_no_show(
    slug: str,
    session: AsyncSession = Depends(get_db),
    _: None = Depends(require_reception_auth),
) -> QueueActionResponse:
    board, label = await queue_service.mark_no_show(session, slug)
    return _action_response(board, label)


@router.post("/{slug}/actions/reinstate/{token_id}", response_model=QueueActionResponse)
async def reinstate(
    slug: str,
    token_id: UUID,
    session: AsyncSession = Depends(get_db),
    _: None = Depends(require_reception_auth),
) -> QueueActionResponse:
    board, label = await queue_service.reinstate_token(session, slug, token_id)
    return _action_response(board, label)


@router.post("/{slug}/actions/recall", response_model=QueueActionResponse)
async def recall_current(
    slug: str,
    session: AsyncSession = Depends(get_db),
    _: None = Depends(require_reception_auth),
) -> QueueActionResponse:
    board, label = await queue_service.recall_current(session, slug)
    return QueueActionResponse(board=board, undo=None)


@router.post("/{slug}/actions/undo", response_model=QueueBoardState)
async def undo_action(
    slug: str,
    session: AsyncSession = Depends(get_db),
    _: None = Depends(require_reception_auth),
) -> QueueBoardState:
    return await queue_service.undo_last_action(session, slug)


@router.get("/{slug}/stream")
async def stream_queue(
    slug: str,
    session: AsyncSession = Depends(get_db),
    _: None = Depends(require_reception_auth),
) -> StreamingResponse:
    venue = await queue_service.get_venue_by_slug(session, slug)
    channel = channel_for_venue(venue.id)

    async def event_generator():
        queue = await subscribe(channel)
        try:
            async with async_session_factory() as stream_session:
                board = await queue_service.load_board(stream_session, slug)
            yield f"event: queue_state\ndata: {board.model_dump_json()}\n\n"
            while True:
                _ = await queue.get()
                async with async_session_factory() as stream_session:
                    board = await queue_service.load_board(stream_session, slug)
                yield f"event: queue_state\ndata: {board.model_dump_json()}\n\n"
        finally:
            await unsubscribe(channel, queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")