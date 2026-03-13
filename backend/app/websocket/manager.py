from typing import Dict, List
from fastapi import WebSocket
import json
import asyncio
import redis.asyncio as redis
from ..config import settings
import logging

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
        self.redis = None
        self.pubsub = None

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)

    def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            try:
                self.active_connections[user_id].remove(websocket)
                if not self.active_connections[user_id]:
                    del self.active_connections[user_id]
            except ValueError:
                pass

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast_to_user(self, user_id: str, message: dict):
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"Error sending websocket message: {e}")

    async def init_redis(self):
        try:
            self.redis = await redis.from_url(settings.REDIS_URL, decode_responses=True)
            # Check connection
            await self.redis.ping()
            self.pubsub = self.redis.pubsub()
            await self.pubsub.subscribe("shipment_updates")
            asyncio.create_task(self._listen_to_redis())
            asyncio.create_task(self._heartbeat())
            logger.info("Successfully connected to Redis for WebSockets")
        except Exception as e:
            logger.warning(f"Could not connect to Redis: {e}. Live updates will be disabled (falling back to polling).")
            self.redis = None

    async def _heartbeat(self):
        """Send a ping to all active connections every 30 seconds to keep them alive."""
        while True:
            await asyncio.sleep(30)
            ping_message = {"type": "HEARTBEAT", "status": "ping"}
            for user_id in list(self.active_connections.keys()):
                await self.broadcast_to_user(user_id, ping_message)

    async def _listen_to_redis(self):
        if not self.pubsub:
            return
        try:
            async for message in self.pubsub.listen():
                if message["type"] == "message":
                    data = json.loads(message["data"])
                    user_id = data.get("user_id")
                    if user_id:
                        await self.broadcast_to_user(user_id, data)
        except Exception as e:
            logger.error(f"Error in Redis listener: {e}")

manager = ConnectionManager()
