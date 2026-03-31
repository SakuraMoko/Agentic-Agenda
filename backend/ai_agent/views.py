import json
from django.http import StreamingHttpResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .agent import run_agent_stream


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def chat_view(request):
    """
    POST /api/ai/chat/
    Body: { "message": "帮我创建一个明天截止的任务", "history": [...] }
    Response: SSE 流式文本
    """
    message = request.data.get('message', '').strip()
    history = request.data.get('history', [])

    if not message:
        return Response({'error': '消息不能为空'}, status=400)

    def event_stream():
        try:
            for chunk in run_agent_stream(request.user, message, history):
                # SSE 格式
                data = json.dumps({'content': chunk}, ensure_ascii=False)
                yield f'data: {data}\n\n'
        except Exception as e:
            error_data = json.dumps({'error': str(e)}, ensure_ascii=False)
            yield f'data: {error_data}\n\n'
        finally:
            yield 'data: [DONE]\n\n'

    response = StreamingHttpResponse(
        event_stream(),
        content_type='text/event-stream'
    )
    response['Cache-Control'] = 'no-cache'
    response['X-Accel-Buffering'] = 'no'
    return response
