"""Run isolated WS tests: ../venv/Scripts/python.exe -m apps.chat.test_ws.

The standalone runner never imports project settings or opens its database.
"""
if __name__ == '__main__':
    from django.conf import settings
    settings.configure(
        SECRET_KEY='isolated-websocket-test-only',
        INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes',
                        'django.contrib.sessions', 'apps.users', 'apps.chat'],
        DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
        AUTH_USER_MODEL='users.User',
        CHANNEL_LAYERS={'default': {'BACKEND': 'channels.layers.InMemoryChannelLayer'}},
        PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'],
        DEFAULT_AUTO_FIELD='django.db.models.BigAutoField', USE_TZ=True,
    )
    import django
    django.setup()

import json
from asgiref.testing import ApplicationCommunicator
from channels.auth import AuthMiddlewareStack
from channels.db import database_sync_to_async
from channels.routing import URLRouter
from django.contrib.auth import get_user_model
from django.test import TransactionTestCase, override_settings
from ..models import Message, Room
from ..routing import websocket_urlpatterns


@override_settings(CHANNEL_LAYERS={'default': {'BACKEND': 'channels.layers.InMemoryChannelLayer'}})
class ChatWebSocketTests(TransactionTestCase):
    def setUp(self):
        self.member = get_user_model().objects.create_user(username='member', display_name='同學')
        self.other = get_user_model().objects.create_user(username='other')
        self.room = Room.objects.create(name='classroom', created_by=self.member)
        self.room.participants.add(self.member)
        self.client.force_login(self.member)
        self.cookie = self.client.cookies['sessionid'].value

    async def socket(self, name='classroom', cookie=None):
        headers = [] if cookie is None else [(b'cookie', f'sessionid={cookie}'.encode())]
        socket = ApplicationCommunicator(
            AuthMiddlewareStack(URLRouter(websocket_urlpatterns)),
            {'type': 'websocket', 'path': f'/ws/chat/{name}/', 'headers': headers,
             'query_string': b'', 'subprotocols': []},
        )
        self.addCleanup(socket.stop, exceptions=False)
        await socket.send_input({'type': 'websocket.connect'})
        return socket, await socket.receive_output(timeout=2)

    async def test_nonmember_and_missing_room_rejected(self):
        await database_sync_to_async(self.room.participants.clear)()
        for name in ['classroom', 'missing']:
            socket, event = await self.socket(name, self.cookie)
            self.assertEqual(event, {'type': 'websocket.close', 'code': 4403})
            await socket.send_input({'type': 'websocket.disconnect', 'code': 1000})
            await socket.wait(timeout=2)

    async def test_chinese_room_session_message_and_author(self):
        self.room.name = '班級'
        await database_sync_to_async(self.room.save)()
        socket, event = await self.socket('班級', self.cookie)
        self.assertEqual(event['type'], 'websocket.accept')
        await socket.send_input({'type': 'websocket.receive', 'text': json.dumps(
            {'content': '  你好  ', 'author': self.other.pk, 'room': 999})})
        message = json.loads((await socket.receive_output(timeout=2))['text'])
        self.assertEqual(message['content'], '你好')
        self.assertEqual(message['author'], self.member.pk)
        self.assertEqual(message['author_name'], '同學')
        self.assertEqual(message['room'], self.room.pk)
        self.assertEqual(await database_sync_to_async(Message.objects.count)(), 1)
        await socket.send_input({'type': 'websocket.disconnect', 'code': 1000})
        await socket.wait(timeout=2)

    async def test_invalid_content_rejected_without_database_write(self):
        socket, event = await self.socket(cookie=self.cookie)
        self.assertEqual(event['type'], 'websocket.accept')
        for content in ['', '   ', 'x' * 2001]:
            await socket.send_input({'type': 'websocket.receive', 'text': json.dumps({'content': content})})
            error = json.loads((await socket.receive_output(timeout=2))['text'])
            self.assertIn('error', error)
        self.assertEqual(await database_sync_to_async(Message.objects.count)(), 0)
        await socket.send_input({'type': 'websocket.disconnect', 'code': 1000})
        await socket.wait(timeout=2)

    async def test_anonymous_rejected(self):
        socket, event = await self.socket()
        self.assertEqual(event, {'type': 'websocket.close', 'code': 4401})
        await socket.send_input({'type': 'websocket.disconnect', 'code': 1000})
        await socket.wait(timeout=2)


if __name__ == '__main__':
    from django.test.runner import DiscoverRunner
    raise SystemExit(bool(DiscoverRunner(verbosity=2).run_tests(['apps.chat.test_ws'])))
