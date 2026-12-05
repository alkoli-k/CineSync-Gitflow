import asyncio
import json
from websockets.server import WebSocketServerProtocol
from server.state import ONLINE_USERS, ROOMS, Room


async def safe_send(ws: WebSocketServerProtocol, payload: dict):
    try:
        await ws.send(json.dumps(payload, ensure_ascii=False))
    except Exception:
        pass


async def broadcast_room(room: Room, payload: dict):
    if not room.users:
        return
    await asyncio.gather(*(safe_send(ws, payload) for ws in list(room.users.values())))


async def broadcast_lobby_rooms():
    rooms_payload = {
        "action": "rooms_list",
        "rooms": [r.to_lobby_dict() for r in ROOMS.values()],
    }
    targets = [ws for ws, info in list(ONLINE_USERS.items()) if not info.get("room")]
    if targets:
        await asyncio.gather(*(safe_send(ws, rooms_payload) for ws in targets))