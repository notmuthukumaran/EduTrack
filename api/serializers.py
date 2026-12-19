from django.contrib.auth import get_user_model

from rest_framework import serializers


User = get_user_model()


class LoginSerializer(serializers.Serializer):

    username = serializers.CharField(
        max_length=150
    )

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False
    )


class UserSerializer(serializers.ModelSerializer):

    full_name = serializers.CharField(
        source='get_full_name',
        read_only=True
    )

    class Meta:

        model = User

        fields = [
            'id',
            'username',
            'first_name',
            'last_name',
            'full_name',
            'email',
            'role',
            'must_change_password',
        ]

        read_only_fields = fields