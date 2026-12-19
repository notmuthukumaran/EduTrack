from datetime import timedelta

from django.utils import timezone

from rest_framework.response import Response

from .models import PasswordVerificationAttempt


MAX_FAILED_ATTEMPTS = 5

LOCK_DURATION = timedelta(minutes=15)


def verify_account_password(user, password, action, field):

    # Caller must hold a database lock on the user
    # inside an atomic transaction.

    now = timezone.now()

    attempt, _ = (
        PasswordVerificationAttempt.objects
        .select_for_update()
        .get_or_create(
            user=user,
            action=action
        )
    )

    # Check existing lock

    if attempt.locked_until:

        if attempt.locked_until > now:

            return locked_response(
                attempt.locked_until,
                now
            )

        attempt.failed_attempts = 0
        attempt.first_failed_at = None
        attempt.locked_until = None

    # Expire previous verification window

    if (
        attempt.first_failed_at
        and now - attempt.first_failed_at >= LOCK_DURATION
    ):

        attempt.failed_attempts = 0
        attempt.first_failed_at = None

    # Successful verification

    if user.check_password(password):

        attempt.failed_attempts = 0
        attempt.first_failed_at = None
        attempt.locked_until = None

        attempt.save()

        return None

    # Failed verification

    if attempt.first_failed_at is None:

        attempt.first_failed_at = now

    attempt.failed_attempts += 1

    if attempt.failed_attempts >= MAX_FAILED_ATTEMPTS:

        attempt.locked_until = now + LOCK_DURATION

        attempt.save()

        return locked_response(
            attempt.locked_until,
            now
        )

    attempt.save()

    return Response({

        field: ['Incorrect password.'],

        'remaining_attempts': (
            MAX_FAILED_ATTEMPTS - attempt.failed_attempts
        ),

    }, status=400)


def locked_response(locked_until, now):

    retry_after = max(
        1,
        int((locked_until - now).total_seconds()) + 1
    )

    response = Response({

        'message': (
            'Too many failed password verification attempts. '
            'Please try again later.'
        ),

        'code': 'password_verification_locked',

        'retry_after': retry_after,

    }, status=429)

    response['Retry-After'] = str(retry_after)

    return response