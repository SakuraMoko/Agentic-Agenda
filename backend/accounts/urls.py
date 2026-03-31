from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    # JWT 登录 / 刷新
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # 注册相关
    path('captcha/', views.captcha_view, name='captcha'),
    path('send-email-code/', views.send_email_code_view, name='send_email_code'),
    path('register/', views.RegisterView.as_view(), name='register'),

    # 用户信息
    path('me/', views.me_view, name='me'),
    path('logout/', views.logout_view, name='logout'),

    # GitHub OAuth 入口
    path('github/', views.github_login_view, name='github_login'),
]
