"""
WebSocket router for real-time donation tracking.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.orm import Session
from typing import Dict, List
import json
import asyncio

from app.database import get_db
from app.models.donation import Donation
from app.utils.jwt import decode_access_token

router = APIRouter()

# Connection manager
class ConnectionManager:
    def __init__(self):
        # Map: donation_id -> list of websocket connections
        self.connections: Dict[int, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, donation_id: int):
        await websocket.accept()
        if donation_id not in self.connections:
            self.connections[donation_id] = []
        self.connections[donation_id].append(websocket)

    def disconnect(self, websocket: WebSocket, donation_id: int):
        if donation_id in self.connections:
            self.connections[donation_id].remove(websocket)

    async def broadcast_to_donation(self, donation_id: int, message: dict):
        if donation_id in self.connections:
            dead = []
            for ws in self.connections[donation_id]:
                try:
                    await ws.send_json(message)
                except Exception:
                    dead.append(ws)
            for ws in dead:
                self.connections[donation_id].remove(ws)

    async def broadcast_all(self, message: dict):
        for donation_id in self.connections:
            await self.broadcast_to_donation(donation_id, message)


manager = ConnectionManager()


@router.websocket("/tracking/{donation_id}")
async def donation_tracking_ws(
    websocket: WebSocket,
    donation_id: int,
    token: str = Query(...),
):
    """WebSocket endpoint for real-time donation status updates."""
    payload = decode_access_token(token)
    if not payload:
        await websocket.close(code=4001)
        return

    await manager.connect(websocket, donation_id)
    try:
        # Send initial status
        db = next(get_db())
        donation = db.query(Donation).filter(Donation.id == donation_id).first()
        if donation:
            await websocket.send_json({
                "type": "status",
                "donation_id": donation_id,
                "status": donation.status.value,
                "tracking": json.loads(donation.tracking_notes or "[]"),
            })
        db.close()

        while True:
            # Keep connection alive, listen for any client pings
            data = await asyncio.wait_for(websocket.receive_text(), timeout=30)
            if data == "ping":
                await websocket.send_json({"type": "pong"})

    except (WebSocketDisconnect, asyncio.TimeoutError):
        manager.disconnect(websocket, donation_id)
    except Exception as e:
        print(f"[WebSocket] Error: {e}")
        manager.disconnect(websocket, donation_id)


async def notify_donation_update(donation_id: int, status: str, notes: list):
    """Called from donation update API to push real-time updates."""
    await manager.broadcast_to_donation(donation_id, {
        "type": "status_update",
        "donation_id": donation_id,
        "status": status,
        "tracking": notes,
    })


@router.websocket("/emergency")
async def emergency_alerts_ws(websocket: WebSocket, token: str = Query(...)):
    """WebSocket for real-time emergency alert broadcasting."""
    payload = decode_access_token(token)
    if not payload:
        await websocket.close(code=4001)
        return

    await websocket.accept()
    try:
        while True:
            data = await asyncio.wait_for(websocket.receive_text(), timeout=60)
            if data == "ping":
                await websocket.send_json({"type": "pong"})
    except (WebSocketDisconnect, asyncio.TimeoutError):
        pass
