# chat_demo

A tiny WebSocket chat demo using FastAPI for the server and a small asyncio-based client.

## Requirements

This project uses Python 3.10+ and the packages listed in `requirements.txt`:

- fastapi==0.115.2
- uvicorn==0.32.0
- pydantic==2.8.2
- websockets==13.0

Install dependencies into a virtual environment (recommended):

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run the server

Start the FastAPI server (default host 127.0.0.1:8000):

```bash
# from project root
python main.py
# or using uvicorn directly
uvicorn main:app --host 127.0.0.1 --port 8000
```

## Run two clients (simple manual test)

Open two separate terminals and run:

```bash
# terminal 1
python -m client_demo.simple_client alice

# terminal 2
python -m client_demo.simple_client bob
```

Type a message in Alice's terminal (e.g. `Hello Bob`) and press Enter. Bob should immediately see the message even if he's at the prompt.

Notes:
- The client uses an async wrapper around `input()` so incoming messages are printed while you're being prompted.
- Empty messages are ignored by the client.

## Quick test checklist

1. Start server. You should see no errors and server listening on port 8000.
2. Start two clients (alice and bob). Each should print `<user> connected.`
3. From Alice, send: `Hello Bob`. Bob's terminal should show the message prefixed with `[bob got]`.
4. From Bob, reply: `Hi Alice`. Alice should see Bob's message.

## Troubleshooting

- If you see import errors for `fastapi`, `uvicorn`, or `websockets`, ensure your virtualenv is activated and `pip install -r requirements.txt` succeeded.
- If clients don't receive messages: ensure server is running and the clients are connecting to `ws://127.0.0.1:8000/ws/<user_id>`.

## Next improvements

- Add nicer message formatting and timestamps.
- Add a simple test script that spawns server and mock clients for automated verification.
- Add typing and unit tests for services.

## Design and communication

This section explains the high-level design, the main components, and how messages flow between clients and the server.

Components
- Server (FastAPI)
	- `chat/router.py` exposes a WebSocket endpoint at `/ws/{user_id}`.
	- `chat/connection_manager.py` keeps a mapping of connected clients: `Dict[user_id, WebSocket]` and provides `connect`, `disconnect`, and `broadcast` operations.
	- `chat/services/fanout_service.py` contains the fanout logic and currently delegates directly to the connection manager.

- Client (asyncio + websockets)
	- `client_demo/simple_client.py` connects to a user-specific socket `ws://127.0.0.1:8000/ws/<user_id>`.
	- It runs two coroutines: `sender()` (reads user input asynchronously) and `receiver()` (awaits server messages and prints them).

Data shapes
- Client -> Server message (JSON):

```json
{ "content": "Hello Bob" }
```

- Server -> Client message (JSON):

```json
{ "from": "alice", "content": "Hello Bob" }
```

Sequence (simplified)
1. Client `alice` opens a WebSocket to `/ws/alice` and the server calls `ConnectionManager.connect("alice", websocket)`.
2. Client `bob` opens a WebSocket to `/ws/bob` and the server calls `ConnectionManager.connect("bob", websocket)`.
3. `alice` sends `{ "content": "Hello Bob" }` to the server over her socket.
4. Server receives the JSON, wraps it into `{ "from": "alice", "content": "Hello Bob" }`, and calls `FanoutService.fanout_message("alice", message)`.
5. `FanoutService` calls `ConnectionManager.broadcast("alice", message)`.
6. The connection manager iterates its active clients and calls `send_json` on each websocket except the sender (`alice`). Bob's websocket receives the JSON and the client's `receiver()` coroutine prints it.

ASCII flow

```
 alice (client)        server (FastAPI)         bob (client)
		 |   connect       |                       |
		 |---------------> | ConnectionManager     |
		 |                 | .active_connections   |
		 |                 |    {alice: ws_a}      |
		 |                 |                       |
		 |                 | <----- connect bob ----
		 |                 |    {alice: ws_a, bob: ws_b}
		 |                 |                       |
		 | send {content}  |                       |
		 |---------------> | receive_json         |
		 |                 | fanout_message        |
		 |                 | broadcast -> send_json to bob
		 |                 | --------------------->|
		 |                 |                       | bob prints message
```

Edge cases and notes
- If a client disconnects unexpectedly, `WebSocketDisconnect` triggers and the manager removes the websocket from active connections.
- Right now the server broadcasts to every other connected client (simple fanout). If you want rooms or direct messages, add routing logic in `FanoutService`.
- Messages are not persisted; if a client is offline it will miss messages.

