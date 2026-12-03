from django.contrib import admin
from django.urls import include, path
from django.http import JsonResponse


def health(request):
    return JsonResponse({'status': 'ok', 'service': 'class-website-api'})

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', health),
    path('api/auth/', include('apps.users.urls')),
    path('api/chat/', include('apps.chat.urls')),
    path('api/ai/', include('apps.ai_models.urls')),
]
