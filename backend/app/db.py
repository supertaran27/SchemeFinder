"""Small async repository abstraction with MongoDB and local-demo implementations."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

from motor.motor_asyncio import AsyncIOMotorClient

from .config import get_settings


class Database:
    def __init__(self) -> None:
        self.client: AsyncIOMotorClient | None = None
        self.mongo_db: Any = None
        self.memory: dict[str, dict[str, dict[str, Any]]] = {
            "users": {}, "otps": {}, "schemes": {}, "saved_schemes": {}
        }

    @property
    def using_memory(self) -> bool:
        return self.mongo_db is None

    async def connect(self) -> None:
        settings = get_settings()
        if not settings.mongodb_uri:
            return
        self.client = AsyncIOMotorClient(settings.mongodb_uri, serverSelectionTimeoutMS=3000)
        try:
            await self.client.admin.command("ping")
            self.mongo_db = self.client[settings.mongodb_database]
            await self.mongo_db.users.create_index("phone", unique=True)
            await self.mongo_db.schemes.create_index("active")
            await self.mongo_db.saved_schemes.create_index([("user_id", 1), ("scheme_id", 1)], unique=True)
        except Exception:
            # A missing local MongoDB must not block the hackathon demo.
            self.client.close()
            self.client = None
            self.mongo_db = None

    async def close(self) -> None:
        if self.client:
            self.client.close()
            self.client = None
            self.mongo_db = None

    async def reset_memory(self) -> None:
        if self.using_memory:
            for collection in self.memory.values():
                collection.clear()

    def _memory_collection(self, collection: str) -> dict[str, dict[str, Any]]:
        return self.memory[collection]

    @staticmethod
    def _matches(document: dict[str, Any], query: dict[str, Any]) -> bool:
        return all(document.get(key) == value for key, value in query.items())

    async def find_one(self, collection: str, query: dict[str, Any]) -> dict[str, Any] | None:
        if self.mongo_db is not None:
            return await self.mongo_db[collection].find_one(query, {"_id": 0})
        for document in self._memory_collection(collection).values():
            if self._matches(document, query):
                return deepcopy(document)
        return None

    async def insert_one(self, collection: str, document: dict[str, Any]) -> None:
        if self.mongo_db is not None:
            await self.mongo_db[collection].insert_one(deepcopy(document))
            return
        key = str(document.get("id") or document.get("phone") or document.get("key"))
        self._memory_collection(collection)[key] = deepcopy(document)

    async def replace_one(self, collection: str, query: dict[str, Any], document: dict[str, Any], upsert: bool = False) -> None:
        if self.mongo_db is not None:
            await self.mongo_db[collection].replace_one(query, deepcopy(document), upsert=upsert)
            return
        existing = await self.find_one(collection, query)
        if existing is not None or upsert:
            key = str(document.get("id") or document.get("phone") or document.get("key"))
            self._memory_collection(collection)[key] = deepcopy(document)

    async def update_one(self, collection: str, query: dict[str, Any], values: dict[str, Any], upsert: bool = False) -> None:
        if self.mongo_db is not None:
            await self.mongo_db[collection].update_one(query, {"$set": deepcopy(values)}, upsert=upsert)
            return
        document = await self.find_one(collection, query)
        if document is None:
            if not upsert:
                return
            document = dict(query)
        document.update(deepcopy(values))
        key = str(document.get("id") or document.get("phone") or document.get("key"))
        self._memory_collection(collection)[key] = document

    async def find_many(
        self, collection: str, query: dict[str, Any] | None = None, skip: int = 0, limit: int = 20
    ) -> list[dict[str, Any]]:
        query = query or {}
        if self.mongo_db is not None:
            cursor = self.mongo_db[collection].find(query, {"_id": 0}).skip(skip).limit(limit)
            return [item async for item in cursor]
        matches = [deepcopy(item) for item in self._memory_collection(collection).values() if self._matches(item, query)]
        return matches[skip : skip + limit]

    async def count(self, collection: str, query: dict[str, Any] | None = None) -> int:
        query = query or {}
        if self.mongo_db is not None:
            return await self.mongo_db[collection].count_documents(query)
        return sum(self._matches(item, query) for item in self._memory_collection(collection).values())


db = Database()
