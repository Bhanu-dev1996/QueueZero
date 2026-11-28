import asyncio
import json
from collections import defaultdict
from typing import Any
from uuid import UUID

_subscribers: dict[str, set[asyncio.Queue[str]]] = defaultdict(set)
_lock = asyncio.Lock()


def channel_for_venue(venue_id: UUID) -> str:
    return f"venue:{venue_id}"


async def subscribe(channel: str) -> asyncio.Queue[str]:
    queue: asyncio.Queue[str] = asyncio.Queue(maxsize=32)
    async with _lock:
        _subscribers[channel].add(queue)
    return queue


async def unsubscribe(channel: str, queue: asyncio.Queue[str]) -> None:
    async with _lock:
        _subscribers[channel].discard(queue)


async def publish(channel: str, payload: dict[str, Any]) -> None:
    message = json.dumps(payload, default=str)
    async with _lock:
        dead: list[asyncio.Queue[str]] = []
        for queue in _subscribers[channel]:
            try:
                queue.put_nowait(message)
            except asyncio.QueueFull:
                dead.append(queue)
        for queue in dead:
            _subscribers[channel].discard(queue)