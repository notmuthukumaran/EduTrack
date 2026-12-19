from rest_framework import serializers


class ChangePasswordSerializer(serializers.Serializer):

    current_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128
    )

    new_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128
    )

    confirm_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128
    )

    def validate(self, attrs):

        if attrs['new_password'] != attrs['confirm_password']:

            raise serializers.ValidationError({

                'confirm_password': 'Passwords do not match.'

            })

        if attrs['current_password'] == attrs['new_password']:

            raise serializers.ValidationError({

                'new_password': (
                    'New password must be different '
                    'from the current password.'
                )

            })

        return attrs


class ResetPasswordSerializer(serializers.Serializer):

    admin_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128
    )

    new_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128
    )

    confirm_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128
    )

    def validate(self, attrs):

        if attrs['new_password'] != attrs['confirm_password']:

            raise serializers.ValidationError({

                'confirm_password': 'Passwords do not match.'

            })

        return attrs