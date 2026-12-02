from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from .models import Room, Message


class ChatAPITests(APITestCase):
    def setUp(self):
        self.member = get_user_model().objects.create_user(username='member')
        self.other = get_user_model().objects.create_user(username='other')
        self.room = Room.objects.create(name='班級', created_by=self.member)
        self.room.participants.add(self.member)
        self.url = '/api/chat/rooms/班級/messages/'

    def test_member_can_send_and_read(self):
        self.client.force_authenticate(self.member)
        response = self.client.post(self.url, {'content': ' hello ', 'author': self.other.pk}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['author'], self.member.pk)
        self.assertEqual(response.data['content'], 'hello')
        self.assertEqual(len(self.client.get(self.url).data), 1)

    def test_non_member_cannot_read_or_send(self):
        Message.objects.create(room=self.room, author=self.member, content='private')
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(self.client.post(self.url, {'content': 'hello'}).status_code, 404)
        self.assertEqual(Message.objects.count(), 1)

    def test_anonymous_denied(self):
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.assertEqual(self.client.post(self.url, {'content': 'hello'}).status_code, 401)

    def test_invalid_content(self):
        self.client.force_authenticate(self.member)
        for value in ['', '   ', 'x' * 2001]:
            self.assertEqual(self.client.post(self.url, {'content': value}).status_code, 400)
        self.assertEqual(Message.objects.count(), 0)
