from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from rest_framework import serializers

from trainers.models import Trainer


User = get_user_model()


# Trainer List and Profile Serializer

class TrainerSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    first_name = serializers.CharField(
        source='user.first_name',
        read_only=True
    )

    last_name = serializers.CharField(
        source='user.last_name',
        read_only=True
    )

    email = serializers.EmailField(
        source='user.email',
        read_only=True
    )

    full_name = serializers.CharField(
        source='user.get_full_name',
        read_only=True
    )

    is_active = serializers.BooleanField(
        source='user.is_active',
        read_only=True
    )

    class Meta:

        model = Trainer

        fields = [
            'id',
            'trainer_id',
            'username',
            'first_name',
            'last_name',
            'full_name',
            'email',
            'phone',
            'date_of_birth',
            'gender',
            'address',
            'qualification',
            'specialization',
            'experience',
            'joining_date',
            'status',
            'is_active',
            'created_at',
            'updated_at',
        ]

        read_only_fields = fields


# Trainer Create and Update Serializer

class TrainerWriteSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        max_length=150,
        required=False
    )

    first_name = serializers.CharField(
        max_length=150
    )

    last_name = serializers.CharField(
        max_length=150,
        required=False,
        allow_blank=True
    )

    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True,
        required=False,
        trim_whitespace=False
    )

    class Meta:

        model = Trainer

        fields = [
            'trainer_id',
            'username',
            'first_name',
            'last_name',
            'email',
            'password',
            'phone',
            'date_of_birth',
            'gender',
            'address',
            'qualification',
            'specialization',
            'experience',
            'joining_date',
        ]


    # Username Validation

    def validate_username(self, value):

        value = User.normalize_username(value.strip())

        if not value:

            raise serializers.ValidationError(
                'Username is required.'
            )

        username_field = User._meta.get_field('username')

        try:

            username_field.run_validators(value)

        except ValidationError as error:

            raise serializers.ValidationError(
                error.messages
            )

        users = User.objects.filter(
            username__iexact=value
        )

        if self.instance:

            users = users.exclude(
                pk=self.instance.user_id
            )

        if users.exists():

            raise serializers.ValidationError(
                'This username already exists.'
            )

        return value


    # Email Validation

    def validate_email(self, value):

        value = value.strip().lower()

        users = User.objects.filter(
            email__iexact=value
        )

        if self.instance:

            users = users.exclude(
                pk=self.instance.user_id
            )

        if users.exists():

            raise serializers.ValidationError(
                'This email is already registered.'
            )

        return value


    # Phone Number Validation

    def validate_phone(self, value):

        value = value.strip()

        if not value.isascii() or not value.isdigit():

            raise serializers.ValidationError(
                'Phone number must contain only digits.'
            )

        if len(value) < 10 or len(value) > 15:

            raise serializers.ValidationError(
                'Enter a valid phone number.'
            )

        return value


    # Date of Birth Validation

    def validate_date_of_birth(self, value):

        if value >= timezone.localdate():

            raise serializers.ValidationError(
                'Enter a valid date of birth.'
            )

        return value


    # Experience Validation

    def validate_experience(self, value):

        if value < 0:

            raise serializers.ValidationError(
                'Experience cannot be negative.'
            )

        if value > 60:

            raise serializers.ValidationError(
                'Enter a valid number of years.'
            )

        return value


    # Joining Date Validation

    def validate_joining_date(self, value):

        if value > timezone.localdate():

            raise serializers.ValidationError(
                'Joining date cannot be in the future.'
            )

        return value


    # Account Validation

    def validate(self, attrs):

        if self.instance is None:

            errors = {}

            if not attrs.get('username'):

                errors['username'] = 'Username is required.'

            if not attrs.get('password'):

                errors['password'] = 'Password is required.'

            if errors:

                raise serializers.ValidationError(errors)

        elif 'password' in attrs:

            raise serializers.ValidationError({

                'password': 'Use the password reset feature.'

            })


        # Validate Date of Birth and Joining Date

        date_of_birth = attrs.get(
            'date_of_birth',
            getattr(self.instance, 'date_of_birth', None)
        )

        joining_date = attrs.get(
            'joining_date',
            getattr(self.instance, 'joining_date', None)
        )

        if date_of_birth and joining_date:

            if joining_date <= date_of_birth:

                raise serializers.ValidationError({

                    'joining_date':
                        'Joining date must be after date of birth.'

                })


        # Password Validation

        password = attrs.get('password')

        if password:

            temporary_user = User(

                username=attrs.get('username', ''),

                first_name=attrs.get('first_name', ''),

                last_name=attrs.get('last_name', ''),

                email=attrs.get('email', ''),

            )

            try:

                validate_password(
                    password,
                    user=temporary_user
                )

            except ValidationError as error:

                raise serializers.ValidationError({

                    'password': error.messages

                })

        return attrs


    # Create Trainer and Login Account

    @transaction.atomic
    def create(self, validated_data):

        username = validated_data.pop('username')

        password = validated_data.pop('password')

        first_name = validated_data.pop('first_name')

        last_name = validated_data.pop('last_name', '')

        email = validated_data.pop('email')

        user = User.objects.create_user(

            username=username,

            password=password,

            first_name=first_name,

            last_name=last_name,

            email=email,

            role='trainer',

            is_active=True,

        )

        trainer = Trainer.objects.create(

            user=user,

            status='active',

            **validated_data

        )

        return trainer


    # Update Trainer and Login Account

    @transaction.atomic
    def update(self, instance, validated_data):

        instance = Trainer.objects.select_for_update().get(
            pk=instance.pk
        )

        user = User.objects.select_for_update().get(
            pk=instance.user_id
        )

        user_fields = [
            'username',
            'first_name',
            'last_name',
            'email',
        ]

        for field in user_fields:

            if field in validated_data:

                setattr(
                    user,
                    field,
                    validated_data.pop(field)
                )

        user.save(update_fields=user_fields)

        for field, value in validated_data.items():

            setattr(instance, field, value)

        instance.save()

        return instance