import re
from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    confirm_password = serializers.CharField(write_only=True, min_length=6)
    email_code = serializers.CharField(write_only=True)
    # 保留字段，前端仍展示图形验证码；注册阶段不再重复校验，避免流程中途失效
    captcha_key = serializers.CharField(write_only=True, required=False, allow_blank=True)
    captcha_code = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password',
            'confirm_password', 'email_code',
            'captcha_key', 'captcha_code'
        ]

    def validate_username(self, value: str):
        value = value.strip()
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('用户名已存在')
        if len(value) < 3:
            raise serializers.ValidationError('用户名至少 3 位')
        return value

    def validate_email(self, value: str):
        value = value.strip().lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('邮箱已被注册')
        if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', value):
            raise serializers.ValidationError('邮箱格式不正确')
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({'confirm_password': '两次密码不一致'})

        email = attrs['email'].lower()
        code = (attrs['email_code'] or '').strip()
        email_real = cache.get(f"email_code:{email}")
        if not email_real or email_real != code:
            raise serializers.ValidationError({'email_code': '邮箱验证码错误或已过期'})

        return attrs

    def create(self, validated_data):
        validated_data.pop('confirm_password', None)
        validated_data.pop('email_code', None)
        validated_data.pop('captcha_key', None)
        validated_data.pop('captcha_code', None)

        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
        )

        # 注册成功后删除邮箱验证码，防止复用
        cache.delete(f"email_code:{user.email.lower()}")
        return user
