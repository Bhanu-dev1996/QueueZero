from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import owner, tokens, venues

app = FastAPI(
    title="QueueZero API",
    version="0.2.0-phase2",
    description="Queue API: core loop, alerts, leave/rejoin, hours, owner setup.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.cors_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
async def root() -> dict[str, str]:
    return {"service": "queuezero-api", "phase": "phase-1-step-1"}


app.include_router(venues.router)
app.include_router(tokens.router)
app.include_router(owner.router)