import random
import string
from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.mail import send_mail
from django.conf import settings
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import UserSerializer, RegisterSerializer


class RegisterView(generics.CreateAPIView):
    """用户注册"""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def captcha_view(request):
    """生成图形验证码（SVG）"""
    chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    key = ''.join(random.choices(string.ascii_lowercase + string.digits, k=24))
    cache.set(f'captcha:{key}', chars, timeout=300)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="120" height="40">
      <rect width="100%" height="100%" fill="#f6f1ea"/>
      <text x="50%" y="55%" dominant-baseline="middle" text-anchor="middle"
            font-size="22" font-family="monospace" font-weight="700" fill="#d4621a"
            letter-spacing="4">{chars}</text>
    </svg>'''

    return Response({'captcha_key': key, 'captcha_svg': svg})


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def send_email_code_view(request):
    """发送邮箱验证码"""
    email = (request.data.get('email') or '').strip().lower()
    captcha_key = (request.data.get('captcha_key') or '').strip()
    captcha_code = (request.data.get('captcha_code') or '').strip()

    if not email:
        return Response({'detail': '请输入邮箱'}, status=400)

    if not captcha_key or not captcha_code:
        return Response({'detail': '请输入图形验证码'}, status=400)

    captcha_real = cache.get(f'captcha:{captcha_key}')
    if not captcha_real or captcha_real.lower() != captcha_code.lower():
        return Response({'detail': '图形验证码错误或已过期'}, status=400)

    # 图形验证码仅用于“发送邮箱验证码”这一关，验证通过后立即失效，防止复用
    cache.delete(f'captcha:{captcha_key}')

    code = ''.join(random.choices(string.digits, k=6))
    cache.set(f'email_code:{email}', code, timeout=600)

    try:
        send_mail(
            subject='Agentic Agenda 邮箱验证码',
            message=f'你的验证码是：{code}，10分钟内有效。',
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@agentic.local'),
            recipient_list=[email],
            fail_silently=False,
        )
    except Exception:
        # 开发环境没配置 SMTP 时，允许继续（验证码仍可用）
        pass

    resp = {'detail': '验证码已发送，请查收邮箱'}
    if settings.DEBUG:
        resp['dev_email_code'] = code
    return Response(resp)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def me_view(request):
    """获取当前用户信息"""
    return Response(UserSerializer(request.user).data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout_view(request):
    """登出（客户端删除 Token 即可，此处可做黑名单扩展）"""
    return Response({'detail': '已登出'}, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def github_login_view(request):
    """跳转 GitHub OAuth（由 allauth 处理）"""
    from django.shortcuts import redirect
    return redirect('/accounts/github/login/')
