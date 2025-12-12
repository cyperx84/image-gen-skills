"""WebSocket endpoint for real-time communication."""

import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from agent.core.agent import Agent

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time bidirectional communication.

    Protocol:
        Client sends JSON messages:
        ```json
        {
            "type": "query",
            "prompt": "Your prompt here",
            "skills": ["imagegen"]  // optional
        }
        ```

        Server responds with:
        ```json
        {"type": "content", "data": "Response chunk"}
        {"type": "tool_call", "data": {"name": "...", "args": {...}}}
        {"type": "done"}
        {"type": "error", "data": "Error message"}
        ```

    Example (JavaScript):
        ```javascript
        const ws = new WebSocket('ws://localhost:8080/ws');

        ws.onmessage = (event) => {
            const msg = JSON.parse(event.data);
            if (msg.type === 'content') {
                console.log(msg.data);
            } else if (msg.type === 'done') {
                console.log('Response complete');
            }
        };

        ws.send(JSON.stringify({
            type: 'query',
            prompt: 'Generate an image of a sunset'
        }));
        ```
    """
    await websocket.accept()
    logger.info("WebSocket connection accepted")

    agent = Agent()

    try:
        while True:
            # Receive message
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "query":
                prompt = data.get("prompt", "")
                skills = data.get("skills")

                if skills:
                    agent = Agent(skills=skills)

                # Stream response
                try:
                    async for response in agent.query(prompt, stream=True):
                        await websocket.send_json({
                            "type": "content",
                            "data": response.content,
                        })

                        if response.tool_calls:
                            for tool_call in response.tool_calls:
                                await websocket.send_json({
                                    "type": "tool_call",
                                    "data": tool_call,
                                })

                    # Signal completion
                    await websocket.send_json({"type": "done"})

                except Exception as e:
                    logger.error(f"Query error: {e}")
                    await websocket.send_json({
                        "type": "error",
                        "data": str(e),
                    })

            elif msg_type == "ping":
                await websocket.send_json({"type": "pong"})

            elif msg_type == "new_session":
                agent.new_session()
                await websocket.send_json({
                    "type": "session_cleared",
                    "data": agent.session.id,
                })

            else:
                await websocket.send_json({
                    "type": "error",
                    "data": f"Unknown message type: {msg_type}",
                })

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await websocket.send_json({
                "type": "error",
                "data": str(e),
            })
        except Exception:
            pass
