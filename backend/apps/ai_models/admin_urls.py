from django.urls import path
from .views import ai_chat

urlpatterns = [
    path('api/chat/', ai_chat, name='ai_chat'),
]