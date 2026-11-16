import os
import logging
from pymongo import MongoClient, ASCENDING
from bson import ObjectId
from bson.errors import InvalidId

logger = logging.getLogger(__name__)

# Module-level client and database instances
_client = None
_db = None
_is_mock = False


def is_valid_object_id(val) -> bool:
    """Check if a string is a valid 24-character hex MongoDB ObjectId."""
    if not val or not isinstance(val, str):
        return False
    return ObjectId.is_valid(val)


def to_object_id(val):
    """Safely convert a string to ObjectId, returning None if invalid."""
    if isinstance(val, ObjectId):
        return val
    if not is_valid_object_id(val):
        return None
    try:
        return ObjectId(val)
    except (InvalidId, TypeError):
        return None


def serialize_doc(doc, id_field=None):
    """
    Format a MongoDB document for JSON serialization.
    - Converts ObjectId _id to string (and optional alias id_field).
    - Converts datetime fields to ISO 8601 strings.
    - Converts any nested ObjectId references to strings.
    """
    if not doc:
        return None

    result = {}
    for key, value in doc.items():
        if key == "_id":
            str_id = str(value)
            result["_id"] = str_id
            if id_field:
                result[id_field] = str_id
        elif isinstance(value, ObjectId):
            result[key] = str(value)
        elif hasattr(value, "isoformat"):
            result[key] = value.isoformat()
        elif isinstance(value, list):
            result[key] = [str(item) if isinstance(item, ObjectId) else item for item in value]
        else:
            result[key] = value

    return result


def init_db(app=None, config=None, force_mock=False):
    """
    Initialize MongoDB client, connect to database, and ensure indexes.
    Falls back cleanly to mongomock if MongoDB is not reachable and app allows.
    """
    global _client, _db, _is_mock

    mongo_uri = None
    db_name = "devvault"

    if config:
        mongo_uri = getattr(config, "MONGO_URI", None)
        db_name = getattr(config, "DB_NAME", "devvault")
    elif app:
        mongo_uri = app.config.get("MONGO_URI")
        db_name = app.config.get("DB_NAME", "devvault")
    else:
        mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/devvault")
        db_name = os.getenv("DB_NAME", "devvault")

    if force_mock:
        import mongomock
        _client = mongomock.MongoClient()
        _db = _client[db_name]
        _is_mock = True
        logger.info("DevVault initialized with in-memory Mock MongoDB.")
        _create_indexes(_db)
        return _db

    try:
        # Set a short timeout (2 seconds) so server start does not hang if Mongo is offline
        client = MongoClient(mongo_uri, serverSelectionTimeoutMS=2000)
        # Verify connection
        client.admin.command("ping")
        _client = client
        _db = _client[db_name]
        _is_mock = False
        logger.info(f"Connected to MongoDB at {mongo_uri} (Database: {db_name})")
    except Exception as exc:
        allow_mock = os.getenv("ALLOW_MOCK_FALLBACK", "true").lower() in ("true", "1", "yes")
        if allow_mock:
            import mongomock
            logger.warning(
                f"Could not connect to MongoDB at {mongo_uri} ({exc}). "
                "Falling back to in-memory Mock MongoDB so the application runs immediately."
            )
            _client = mongomock.MongoClient()
            _db = _client[db_name]
            _is_mock = True
        else:
            raise exc

    _create_indexes(_db)
    return _db


def _create_indexes(db):
    """
    Create required MongoDB indexes:
    - projects: project_name
    - members: email
    - tasks: status
    - tasks: project_id
    """
    try:
        db.projects.create_index([("project_name", ASCENDING)])
        db.members.create_index([("email", ASCENDING)], unique=True)
        db.tasks.create_index([("status", ASCENDING)])
        db.tasks.create_index([("project_id", ASCENDING)])
        logger.info("MongoDB indexes verified/created successfully.")
    except Exception as e:
        logger.warning(f"Note on index creation: {e}")


def get_db():
    """Get active MongoDB database instance."""
    global _db
    if _db is None:
        init_db()
    return _db


def is_mock_db():
    """Returns True if running on in-memory mock."""
    return _is_mock


def close_db():
    """Close MongoDB connection."""
    global _client, _db
    if _client:
        _client.close()
        _client = None
        _db = None
