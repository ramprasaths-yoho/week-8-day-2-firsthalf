"""Persistent long-term fact memory backed by Qdrant local mode."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4
from qdrant_client import QdrantClient, models
from src.embeddings import embed, DIMENSION

COLLECTION = "agent_facts"

class FactMemory:
    def __init__(self, path: str = "storage/qdrant"):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.client = QdrantClient(path=path)
        existing = [c.name for c in self.client.get_collections().collections]
        if COLLECTION not in existing:
            self.client.create_collection(
                collection_name=COLLECTION,
                vectors_config=models.VectorParams(size=DIMENSION, distance=models.Distance.COSINE),
            )

    def add_fact(self, fact: str, days_to_live: int = 30) -> str:
        if not fact or not fact.strip():
            raise ValueError("Fact cannot be empty.")
        now = datetime.now(timezone.utc)
        fact_id = str(uuid4())
        self.client.upsert(
            collection_name=COLLECTION,
            points=[models.PointStruct(
                id=fact_id,
                vector=embed(fact),
                payload={
                    "fact": fact.strip(),
                    "created_at": now.isoformat(),
                    "expires_at": (now + timedelta(days=days_to_live)).isoformat(),
                },
            )],
        )
        return fact_id

    def search(self, query: str, limit: int = 3) -> list[dict]:
        now = datetime.now(timezone.utc)
        hits = self.client.query_points(
            collection_name=COLLECTION,
            query=embed(query),
            limit=limit,
            with_payload=True,
        ).points
        results = []
        for hit in hits:
            payload = hit.payload or {}
            expiry = datetime.fromisoformat(payload["expires_at"])
            if expiry > now:
                results.append({"id": str(hit.id), **payload, "score": hit.score})
        return results

    def list_facts(self) -> list[dict]:
        points, _ = self.client.scroll(
            collection_name=COLLECTION, limit=1000, with_payload=True, with_vectors=False
        )
        now = datetime.now(timezone.utc)
        facts = []
        for point in points:
            payload = point.payload or {}
            if datetime.fromisoformat(payload["expires_at"]) > now:
                facts.append({"id": str(point.id), **payload})
        return facts

    def delete_fact(self, fact_id: str) -> None:
        self.client.delete(
            collection_name=COLLECTION,
            points_selector=models.PointIdsList(points=[fact_id]),
        )

    def close(self):
        self.client.close()
