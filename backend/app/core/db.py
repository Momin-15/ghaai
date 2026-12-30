"""
Database access. Uses a real MongoDB (via pymongo) when MONGO_URI is set,
and falls back to mongomock (in-memory, no server needed) otherwise -- so
the app and the test suite both work without a live database.
"""
from .config import settings

_client = None


def get_client():
    global _client
    if _client is not None:
        return _client

    if settings.MONGO_URI:
        from pymongo import MongoClient

        _client = MongoClient(settings.MONGO_URI)
    else:
        import mongomock

        _client = mongomock.MongoClient()
    return _client


def get_db():
    return get_client()[settings.MONGO_DB_NAME]


def reset_client():
    """Used by tests to force a fresh in-memory database per test module."""
    global _client
    _client = None
