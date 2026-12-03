from rest_framework import serializers
from .models import Message, Room


class RoomSerializer(serializers.ModelSerializer):
    participants_count = serializers.SerializerMethodField()

    class Meta:
        model = Room
        fields = ['id', 'name', 'description', 'created_by', 'created_at', 'participants_count']
        read_only_fields = ['id', 'created_by', 'created_at']

    def get_participants_count(self, obj):
        return obj.participants.count()


class MessageSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.display_name', read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'room', 'author', 'author_name', 'content', 'created_at']
        read_only_fields = ['id', 'room', 'author', 'created_at']

    def validate_content(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('訊息不可為空白。')
        return value


class MessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'content']
        read_only_fields = ['id']

    def validate_content(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('訊息不可為空白。')
        return value
