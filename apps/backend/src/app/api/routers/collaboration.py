"""
ResearchCode Nexus — Collaboration Router

Real-time collaborative editing via WebSockets (Yjs protocol).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_token
from app.models.database import get_session
from app.models.tables import CollaborativeSession, Pipeline
from app.schemas.common import SuccessResponse

router = APIRouter(prefix="/collaboration", tags=["Collaboration"])


class CollaborationManager:
    """Manages real-time collaborative editing sessions."""

    def __init__(self) -> None:
        # room_id -> list of WebSocket connections
        self.rooms: dict[str, list[WebSocket]] = {}
        # websocket -> user_id
        self.user_sockets: dict[WebSocket, str] = {}

    async def join(self, websocket: WebSocket, room_id: str, user_id: str) -> None:
        await websocket.accept()
        if room_id not in self.rooms:
            self.rooms[room_id] = []
        self.rooms[room_id].append(websocket)
        self.user_sockets[websocket] = user_id

        # Notify others
        await self.broadcast(
            room_id,
            {
                "type": "user_joined",
                "user_id": user_id,
                "active_users": self.get_active_users(room_id),
            },
            exclude=websocket,
        )

    def leave(self, websocket: WebSocket, room_id: str) -> str | None:
        user_id = self.user_sockets.pop(websocket, None)
        if room_id in self.rooms and websocket in self.rooms[room_id]:
            self.rooms[room_id].remove(websocket)
            if not self.rooms[room_id]:
                del self.rooms[room_id]
        return user_id

    async def broadcast(
        self,
        room_id: str,
        message: dict,
        exclude: WebSocket | None = None,
    ) -> None:
        if room_id not in self.rooms:
            return
        disconnected = []
        for ws in self.rooms[room_id]:
            if ws is exclude:
                continue
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(ws)
        for ws in disconnected:
            self.leave(ws, room_id)

    def get_active_users(self, room_id: str) -> list[str]:
        if room_id not in self.rooms:
            return []
        users = []
        for ws in self.rooms[room_id]:
            user_id = self.user_sockets.get(ws)
            if user_id:
                users.append(user_id)
        return users


collaboration_manager = CollaborationManager()


@router.websocket("/ws/{pipeline_id}")
async def collaboration_websocket(
    websocket: WebSocket,
    pipeline_id: str,
    token: str | None = None,
) -> None:
    """
    WebSocket for real-time collaborative pipeline editing.

    Uses a simple broadcast protocol (Yjs integration-ready).
    The frontend uses Yjs for CRDT-based document sync.
    """
    # Authenticate via token
    if token is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    try:
        payload = decode_token(token)
        user_id = payload.sub
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    room_id = f"pipeline:{pipeline_id}"

    async with collaboration_manager as mgr:
        await mgr.join(websocket, room_id, user_id)

        try:
            # Send initial state
            await websocket.send_json({
                "type": "init",
                "room_id": room_id,
                "active_users": mgr.get_active_users(room_id),
            })

            while True:
                data = await websocket.receive_json()
                msg_type = data.get("type")

                if msg_type == "awareness_update":
                    # Yjs awareness update — broadcast to room
                    await mgr.broadcast(room_id, {
                        "type": "awareness_update",
                        "user_id": user_id,
                        "awareness": data.get("awareness", {}),
                    })

                elif msg_type == "sync":
                    # Yjs document sync — broadcast to others
                    await mgr.broadcast(room_id, {
                        "type": "sync",
                        "user_id": user_id,
                        "update": data.get("update", ""),
                    }, exclude=websocket)

                elif msg_type == "cursor":
                    # Cursor position update
                    await mgr.broadcast(room_id, {
                        "type": "cursor",
                        "user_id": user_id,
                        "cursor": data.get("cursor", {}),
                    }, exclude=websocket)

        except WebSocketDisconnect:
            user_id = mgr.leave(websocket, room_id)
            if user_id:
                await mgr.broadcast(room_id, {
                    "type": "user_left",
                    "user_id": user_id,
                    "active_users": mgr.get_active_users(room_id),
                })


# Need to make CollaborationManager async context manager
collaboration_manager.__class__.__aenter__ = lambda self: self
collaboration_manager.__class__.__aexit__ = lambda self, *args: None
