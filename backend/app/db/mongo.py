from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

client: AsyncIOMotorClient = None

def get_client() -> AsyncIOMotorClient:
    global client
    if client is None:
        client = AsyncIOMotorClient(
            settings.MONGO_URI,
            tls=True,
            tlsAllowInvalidCertificates=True,
            serverSelectionTimeoutMS=10000,
        )
    return client

def get_db():
    return get_client()[settings.MONGO_DB_NAME]

def get_users_col():
    return get_db()["users"]

def get_posts_col():
    return get_db()["posts"]

def get_friendships_col():
    return get_db()["friendships"]

async def create_indexes():
    try:
        users = get_users_col()
        await users.create_index("email", unique=True)
        await users.create_index("username", unique=True)

        friendships = get_friendships_col()
        await friendships.create_index(
            [("follower_id", ASCENDING), ("following_id", ASCENDING)], unique=True
        )
        await friendships.create_index("following_id")

        posts = get_posts_col()
        await posts.create_index("author_id")
        await posts.create_index([("created_at", DESCENDING)])

        logger.info("MongoDB indexes created successfully.")
    except Exception as e:
        logger.warning(f"Could not create MongoDB indexes (will retry on first request): {e}")
