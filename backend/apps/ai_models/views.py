from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import openai
import requests
import anthropic
import cohere
from .models import AIProvider, ChatHistory
from .serializers import AIProviderSerializer, ChatHistorySerializer


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def ai_chat(request):
    if request.method == 'GET':
        providers = AIProvider.objects.filter(is_active=True)
        return Response(AIProviderSerializer(providers, many=True).data)

    data = request.data
    user = request.user

    provider_name = data.get('provider_name')
    if not provider_name:
        return Response({'error': 'provider_name is required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        provider = AIProvider.objects.get(name=provider_name, is_active=True)
    except AIProvider.DoesNotExist:
        return Response({'error': 'Provider not found or inactive'}, status=status.HTTP_404_NOT_FOUND)

    prompt = data.get('prompt')
    if not prompt:
        return Response({'error': 'Prompt is required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        response_text = call_ai_provider(provider, data)

        chat_history = ChatHistory.objects.create(
            user=user,
            provider=provider,
            prompt=prompt,
            response=response_text
        )

        return Response({
            'response': response_text,
            'provider': provider.name,
            'model': data.get('model', provider.default_model),
            'history_id': chat_history.id
        })

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def call_ai_provider(provider, data):
    model = data.get('model', provider.default_model)
    max_tokens = data.get('max_tokens', 150)
    temperature = data.get('temperature', 0.7)
    messages = data.get('messages', [{'role': 'user', 'content': data.get('prompt')}])

    if provider.provider_type == 'openai':
        openai.api_key = provider.api_key or settings.OPENAI_API_KEY
        completion = openai.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        return completion.choices[0].message.content

    elif provider.provider_type == 'anthropic':
        client = anthropic.Anthropic(api_key=provider.api_key or settings.ANTHROPIC_API_KEY)
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=messages
        )
        return response.content[0].text

    elif provider.provider_type == 'cohere':
        co = cohere.ClientV2(api_key=provider.api_key or settings.COHERE_API_KEY)
        response = co.chat(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        return response.message.content[0].text

    elif provider.provider_type == 'supabase':
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {provider.api_key or settings.SUPABASE_SERVICE_KEY}',
        }
        payload = {
            'model': model,
            'messages': messages,
            'max_tokens': max_tokens,
            'temperature': temperature
        }
        resp = requests.post(f'{provider.api_url}/functions/v1/chat', json=payload, headers=headers)
        resp.raise_for_status()
        return resp.json()['choices'][0]['message']['content']

    elif provider.provider_type == 'custom':
        headers = {'Content-Type': 'application/json'}
        if provider.api_key:
            headers['Authorization'] = f'Bearer {provider.api_key}'

        payload = {
            'model': model,
            'messages': messages,
            'max_tokens': max_tokens,
            'temperature': temperature
        }

        resp = requests.post(provider.api_url, json=payload, headers=headers)
        resp.raise_for_status()
        return resp.json()['choices'][0]['message']['content']

    else:
        raise ValueError(f'Unsupported provider type: {provider.provider_type}')
