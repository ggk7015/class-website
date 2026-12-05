from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'display_name', 'avatar_url', 'bio', 'role']
        read_only_fields = ['id', 'role']


import re

def validate_password_strength(value):
    """Custom password strength validator for class-website registration."""
    errors = []

    # Minimum length check
    if len(value) < 8:
        errors.append('Password must be at least 8 characters long.')

    # Must contain at least one letter
    if not re.search(r'[a-zA-Z]', value):
        errors.append('Password must contain at least one letter.')

    # Must contain at least one number
    if not re.search(r'\d', value):
        errors.append('Password must contain at least one number.')

    # Must not be a commonly used password (basic check against top 1000)
    # This is a lightweight check; for production, use Django's CommonPasswordValidator
    common_passwords = {
        '123456', 'password', '12345678', 'qwerty', '123456789',
        '12345', '1234', '111111', '123123', '123321',
        '1q2w3e', 'admin', 'root', 'guest', 'test', 'demo',
    }
    if value.lower() in common_passwords:
        errors.append('Password is too common. Please choose a more secure password.')

    if errors:
        raise serializers.ValidationError(errors)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'display_name']

    def validate_password(self, value):
        validate_password_strength(value)
        return value

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
