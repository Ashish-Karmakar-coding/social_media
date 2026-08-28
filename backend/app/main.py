from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.core.config import settings
from app.db.mongo import create_indexes
from app.routers import auth, users, friends, posts, feed, search

limiter = Limiter(key_func=get_remote_address)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_indexes()  # non-fatal — errors are caught inside
    yield

app = FastAPI(title="Social Media API", version="1.0.0", lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Vercel deploys on dynamic URLs; restrict to your domain after deploy
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(friends.router, prefix="/friends", tags=["friends"])
app.include_router(posts.router, prefix="/posts", tags=["posts"])
app.include_router(feed.router, tags=["feed"])
app.include_router(search.router, tags=["search"])

@app.get("/health")
async def health():
    return {"status": "ok"}
