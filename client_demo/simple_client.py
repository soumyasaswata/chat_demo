import asyncio
import json
import sys
import websockets
import functools


async def ainput(prompt: str = "") -> str:
    """Async wrapper around blocking input() using the default thread executor."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, functools.partial(input, prompt))


async def chat(user_id):
    uri = f"ws://127.0.0.1:8000/ws/{user_id}"
    async with websockets.connect(uri) as websocket:
        print(f"{user_id} connected.")

        async def sender():
            while True:
                # use async input so receiver can still run
                msg = await ainput(f"{user_id}: ")
                # skip sending empty messages
                if not msg:
                    continue
                await websocket.send(json.dumps({"content": msg}))

        async def receiver():
            while True:
                try:
                    data = await websocket.recv()
                except websockets.ConnectionClosed:
                    print("connection closed")
                    return
                # print incoming message on its own line
                print(f"\n[{user_id} got] {data}")

        await asyncio.gather(sender(), receiver())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python -m client_demo.simple_client <user_id>")
        sys.exit(1)
    asyncio.run(chat(sys.argv[1]))
