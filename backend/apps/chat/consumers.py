import json
from channels.generic.websocket import AsyncWebsocketConsumer
from apps.chat.models import Message, Room
from apps.chat.serializers import MessageCreateSerializer, MessageSerializer


# Allowed origins for WebSocket connections
WEBSOCKET_ALLOWED_ORIGINS = [
    'https://ggk7015.github.io',
    'https://ggk7015.pythonanywhere.com',
    'http://localhost:8000',
    'http://127.0.0.1:8000',
]


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Origin validation for cross-site WebSocket protection
        origin = self.scope.get('origin')
        if origin and origin not in WEBSOCKET_ALLOWED_ORIGINS:
            await self.close(code=4402)  # Invalid origin
            return

        if not self.scope.get('user') or not self.scope['user'].is_authenticated:
            await self.close(code=4401)
            return
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_id = await self.get_room_id()
        if self.room_id is None:
            await self.close(code=4403)
            return
        self.room_group_name = f'chat_{self.room_id}'

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if getattr(self, 'room_group_name', None):
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        serializer = MessageCreateSerializer(data=data)
        if not serializer.is_valid():
            await self.send(text_data=json.dumps({'error': serializer.errors}, ensure_ascii=False))
            return
        message = await self.save_message(serializer.validated_data['content'])

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': MessageSerializer(message).data
            }
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event['message']))

    from channels.db import database_sync_to_async

    @database_sync_to_async
    def get_room_id(self):
        return Room.objects.filter(name=self.room_name, participants=self.scope['user']).values_list('pk', flat=True).first()

    @database_sync_to_async
    def save_message(self, content):
        room = Room.objects.get(name=self.room_name, participants=self.scope['user'])
        return Message.objects.create(room=room, author=self.scope['user'], content=content)