from django.contrib.auth import get_user_model, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.models import (
    PasswordAuditLog,
    PasswordVerificationAttempt,
)

from accounts.password_security import verify_account_password

from students.models import Student
from trainers.models import Trainer

from .permissions import IsAdmin

from .password_serializers import (
    ChangePasswordSerializer,
    ResetPasswordSerializer,
)


User = get_user_model()


# Change Own Password

@never_cache
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password_api(request):

    serializer = ChangePasswordSerializer(
        data=request.data
    )

    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data

    with transaction.atomic():

        user = User.objects.select_for_update().get(
            pk=request.user.pk
        )

        if not user.is_active:

            return Response({

                'message': 'Account is inactive.'

            }, status=403)

        # Reject stale authenticated requests

        if user.password != request.user.password:

            return Response({

                'message': 'Your session has expired.'

            }, status=401)

        # Secure current password verification

        verification_error = verify_account_password(

            user=user,

            password=data['current_password'],

            action='change',

            field='current_password',

        )

        if verification_error is not None:

            return verification_error

        # Validate new password

        try:

            validate_password(
                data['new_password'],
                user=user
            )

        except ValidationError as error:

            return Response({

                'new_password': error.messages

            }, status=400)

        # Save new password

        user.set_password(data['new_password'])

        user.must_change_password = False

        user.active_session_key = None

        user.save(update_fields=[

            'password',
            'must_change_password',
            'active_session_key',

        ])

        PasswordVerificationAttempt.objects.filter(
            user=user
        ).delete()

        # Record audit history

        PasswordAuditLog.objects.create(

            user=user,

            performed_by=user,

            action='changed',

        )

    # Invalidate current session

    logout(request._request)

    return Response({

        'message': (
            'Password changed successfully. '
            'Please log in using your new password.'
        )

    })


# Common Admin Password Reset Function

def reset_account_password(request, profile_id, role):

    serializer = ResetPasswordSerializer(
        data=request.data
    )

    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data

    profile_model = Student if role == 'student' else Trainer

    with transaction.atomic():

        admin = User.objects.select_for_update().get(
            pk=request.user.pk
        )

        if not admin.is_active or admin.role != 'admin':

            return Response({

                'message': 'Permission denied.'

            }, status=403)

        if admin.password != request.user.password:

            return Response({

                'message': 'Your session has expired.'

            }, status=401)

        # Verify administrator password

        verification_error = verify_account_password(

            user=admin,

            password=data['admin_password'],

            action='reset',

            field='admin_password',

        )

        if verification_error is not None:

            return verification_error

        # Lock target profile

        profile = get_object_or_404(

            profile_model.objects.select_for_update(),

            pk=profile_id

        )

        user = get_object_or_404(

            User.objects.select_for_update(),

            pk=profile.user_id,

            role=role

        )

        if user.check_password(data['new_password']):

            return Response({

                'new_password': [
                    'Temporary password must be different '
                    'from the existing password.'
                ]

            }, status=400)

        # Validate temporary password

        try:

            validate_password(
                data['new_password'],
                user=user
            )

        except ValidationError as error:

            return Response({

                'new_password': error.messages

            }, status=400)

        # Reset account password

        user.set_password(data['new_password'])

        user.must_change_password = True

        user.active_session_key = None

        user.save(update_fields=[

            'password',
            'must_change_password',
            'active_session_key',

        ])

        # Clear previous password verification restrictions

        PasswordVerificationAttempt.objects.filter(
            user=user
        ).delete()

        # Record password reset history

        PasswordAuditLog.objects.create(

            user=user,

            performed_by=admin,

            action='reset',

        )

    return Response({

        'message': (
            'Password reset successfully. '
            'The user must change the temporary password '
            'after logging in.'
        )

    })


# Reset Student Password

@never_cache
@api_view(['POST'])
@permission_classes([IsAdmin])
def reset_student_password_api(request, id):

    return reset_account_password(
        request,
        profile_id=id,
        role='student'
    )


# Reset Trainer Password

@never_cache
@api_view(['POST'])
@permission_classes([IsAdmin])
def reset_trainer_password_api(request, id):

    return reset_account_password(
        request,
        profile_id=id,
        role='trainer'
    )