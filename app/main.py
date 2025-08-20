import base64
import json

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()


def b64e(s: str) -> str:
    return base64.b64encode(s.encode("utf-8")).decode("ascii")


def b64d(b: str) -> str:
    return base64.b64decode(b).decode("utf-8", "ignore")


@app.websocket("/ws")
async def ws(ws: WebSocket):
    await ws.accept()
    first = await ws.receive_text()
    try:
        probe = json.loads(first)
    except Exception:
        await ws.close(code=1011)
        return
    if probe.get("msg") != "KrakenD WS proxy starting":
        await ws.close(code=1011)
        return
    await ws.send_text("OK")

    try:
        while True:
            raw = await ws.receive_text()
            env = json.loads(raw)
            payload = b64d(env.get("body", ""))

            uuid = env.get("session", {}).get("uuid")
            room = env.get("session", {}).get("Room")
            url = env.get("url", "")

            out = {
                "url": url,
                "body": b64e(payload + " this is the uuid: " + uuid + " in room " + room),
            }
            await ws.send_text(json.dumps(out))
    except WebSocketDisconnect:
        pass
    except WebSocketDisconnect:
        pass
