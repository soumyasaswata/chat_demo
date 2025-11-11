from chat.connection_manager import ConnectionManager

class FanoutService:
    def __init__(self, manager: ConnectionManager):
        self.manager = manager

    async def fanout_message(self, sender_id: str, data: dict):
        await self.manager.broadcast(sender_id, data)
