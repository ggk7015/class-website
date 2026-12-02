from rest_framework import generics, permissions
from .models import Room, Message
from .serializers import RoomSerializer, MessageSerializer, MessageCreateSerializer


class RoomListView(generics.ListCreateAPIView):
    serializer_class = RoomSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Room.objects.filter(participants=self.request.user)

    def perform_create(self, serializer):
        room = serializer.save(created_by=self.request.user)
        room.participants.add(self.request.user)


class MessageListView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        room = Room.objects.filter(
            name=self.kwargs['room_name'], participants=self.request.user
        ).first()
        if room is None:
            from rest_framework.exceptions import NotFound
            raise NotFound('找不到聊天室。')
        return room

    def get_queryset(self):
        return Message.objects.filter(room=self.get_object()).select_related('author')

    def get_serializer_class(self):
        return MessageCreateSerializer if self.request.method == 'POST' else MessageSerializer

    def perform_create(self, serializer):
        serializer.save(room=self.get_object(), author=self.request.user)

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        message = Message.objects.select_related('author').get(pk=response.data['id'])
        response.data = MessageSerializer(message).data
        return response