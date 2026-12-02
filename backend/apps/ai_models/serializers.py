from rest_framework import serializers
from .models import AIProvider, ChatHistory


class AIProviderSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIProvider
        fields = ['id', 'name', 'provider_type', 'api_url', 'api_key', 'default_model', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {'api_key': {'write_only': True}}


class ChatHistorySerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source='provider.name', read_only=True)

    class Meta:
        model = ChatHistory
        fields = ['id', 'user', 'provider', 'provider_name', 'prompt', 'response', 'model_used', 'created_at']
        read_only_fields = ['id', 'user', 'provider', 'created_at']


class AIChatRequestSerializer(serializers.Serializer):
    provider_name = serializers.CharField()
    prompt = serializers.CharField()
    model = serializers.CharField(required=False)
    messages = serializers.ListField(child=serializers.DictField(), required=False)
    max_tokens = serializers.IntegerField(default=150, required=False)
    temperature = serializers.FloatField(default=0.7, required=False)
