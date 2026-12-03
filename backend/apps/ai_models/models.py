from django.db import models
from django.conf import settings
from django.utils import timezone


class AIProvider(models.Model):
    PROVIDER_TYPES = [
        ('openai', 'OpenAI'),
        ('anthropic', 'Anthropic'),
        ('cohere', 'Cohere'),
        ('supabase', 'Supabase'),
        ('custom', 'Custom URL'),
    ]

    name = models.CharField(max_length=50, unique=True)
    provider_type = models.CharField(max_length=20, choices=PROVIDER_TYPES, default='openai')
    api_url = models.URLField(blank=True, help_text='Base URL for API (required for custom/supabase)')
    api_key = models.CharField(max_length=500, blank=True, help_text='API key (stored encrypted in production)')
    default_model = models.CharField(max_length=100, default='gpt-3.5-turbo')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.name} ({self.provider_type})'


class ChatHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    provider = models.ForeignKey(AIProvider, on_delete=models.CASCADE)
    prompt = models.TextField()
    response = models.TextField()
    model_used = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
