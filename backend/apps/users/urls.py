from django.urls import path
from .views import login, me, register

urlpatterns = [
    path('register/', register),
    path('login/', login),
    path('me/', me),
]
