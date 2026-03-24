"""
ResearchCode Nexus — Approval Service

Manages human-in-the-loop approval requests for agent gates.
Supports WebSocket notifications and polling-based approval.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any

from app.core.config import settings


class ApprovalService:
    """
    Manages approval requests and responses.

    In production, this would use Redis pub/sub for real-time notifications.
    """

    def __init__(self) -> None:
        self._pending: dict[str, dict[str, Any]] = {}
        self._responses: dict[str, dict[str, Any]] = {}
        self._lock = asyncio.Lock()

    async def create_request(
        self,
        request_id: str,
        node_id: str,
        run_id: str,
        message: str,
        data: dict[str, Any] | None = None,
        timeout_seconds: int = 3600,
    ) -> None:
        """Create a new approval request."""
        async with self._lock:
            self._pending[request_id] = {
                "request_id": request_id,
                "node_id": node_id,
                "run_id": run_id,
                "message": message,
                "data": data or {},
                "created_at": datetime.now(timezone.utc),
                "expires_at": datetime.now(timezone.utc) + timedelta(seconds=timeout_seconds),
                "status": "pending",
            }

    async def get_request(self, request_id: str) -> dict[str, Any] | None:
        """Get the current state of an approval request."""
        async with self._lock:
            return self._pending.get(request_id) or self._responses.get(request_id)

    async def submit(
        self,
        request_id: str,
        user_id: str,
        approved: bool,
        modifications: dict[str, Any] | None = None,
        comment: str | None = None,
    ) -> None:
        """Submit an approval decision."""
        async with self._lock:
            self._responses[request_id] = {
                "request_id": request_id,
                "user_id": user_id,
                "approved": approved,
                "modifications": modifications,
                "comment": comment,
                "submitted_at": datetime.now(timezone.utc),
                "status": "resolved",
            }
            # Remove from pending
            self._pending.pop(request_id, None)

    async def wait_for_approval(
        self,
        request_id: str,
        timeout_seconds: int = 3600,
    ) -> dict[str, Any]:
        """Wait for an approval response (polling-based)."""
        deadline = datetime.now(timezone.utc) + timedelta(seconds=timeout_seconds)

        while datetime.now(timezone.utc) < deadline:
            async with self._lock:
                if request_id in self._responses:
                    return self._responses[request_id]

            await asyncio.sleep(2)

        return {
            "request_id": request_id,
            "status": "timeout",
            "approved": False,
            "error": "Approval request timed out",
        }

    async def is_approved(self, request_id: str) -> bool | None:
        """Check if an approval request has been resolved (approved=True/False or None=pending)."""
        async with self._lock:
            if request_id in self._responses:
                return self._responses[request_id].get("approved")
            return None


# Singleton
_approval_service: ApprovalService | None = None


def get_approval_service() -> ApprovalService:
    global _approval_service
    if _approval_service is None:
        _approval_service = ApprovalService()
    return _approval_service


__all__ = ["ApprovalService", "get_approval_service"]
