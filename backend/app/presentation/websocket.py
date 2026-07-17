from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, List
import json
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

import asyncio
from app.infrastructure.redis_client import async_redis_client

class ConnectionManager:
    def __init__(self):
        # project_id -> list of active connections
        self.active_connections: Dict[str, List[WebSocket]] = {}
        self.pubsub = async_redis_client.pubsub()
        self.listener_task = None

    async def _redis_listener(self):
        await self.pubsub.psubscribe("project:*:events")
        logger.info("Started Redis PubSub listener for project events")
        try:
            async for message in self.pubsub.listen():
                if message["type"] == "pmessage":
                    channel = message["channel"]
                    data = message["data"]
                    # Extract project_id from channel: "project:{project_id}:events"
                    parts = channel.split(":")
                    if len(parts) >= 3:
                        project_id = parts[1]
                        await self.broadcast(project_id, json.loads(data))
        except asyncio.CancelledError:
            logger.info("Redis PubSub listener cancelled")
            await self.pubsub.punsubscribe("project:*:events")

    def start_listener(self):
        if self.listener_task is None:
            self.listener_task = asyncio.create_task(self._redis_listener())

    async def connect(self, websocket: WebSocket, project_id: str):
        self.start_listener()
        await websocket.accept()
        if project_id not in self.active_connections:
            self.active_connections[project_id] = []
        self.active_connections[project_id].append(websocket)
        logger.info(f"Client connected to project {project_id}")

    def disconnect(self, websocket: WebSocket, project_id: str):
        if project_id in self.active_connections:
            if websocket in self.active_connections[project_id]:
                self.active_connections[project_id].remove(websocket)
            if not self.active_connections[project_id]:
                del self.active_connections[project_id]
        logger.info(f"Client disconnected from project {project_id}")

    async def broadcast(self, project_id: str, message: dict):
        if project_id in self.active_connections:
            for connection in self.active_connections[project_id]:
                try:
                    await connection.send_text(json.dumps(message))
                except Exception as e:
                    logger.error(f"Error sending message to websocket: {e}")
                    # Could remove connection here, but better handled by disconnect event

manager = ConnectionManager()

@router.websocket("/ws/projects/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: str):
    await manager.connect(websocket, project_id)
    try:
        while True:
            data = await websocket.receive_text()
            # In a real scenario we'd do something with the data
            # For now just keep connection alive
            logger.info(f"Received from client {project_id}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket, project_id)
