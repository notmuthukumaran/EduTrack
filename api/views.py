import json

from django.contrib.auth import (
    authenticate,
    login,
    logout,
    get_user_model,
)

from django.db import transaction
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import (
    csrf_protect,
    ensure_csrf_cookie,
)
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from rest_framework.decorators import (
    api_view,
    permission_classes,
)

from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
)

from rest_framework.response import Response

from .serializers import (
    LoginSerializer,
    UserSerializer,
)

from .permissions import (
    IsAdmin,
    IsTrainer,
    IsStudent,
)


User = get_user_model()


# API Status

@never_cache
@api_view(['GET'])
@permission_classes([AllowAny])
def api_status(request):

    return Response({

        'project': 'EduTrack',

        'message': 'EduTrack REST API is working successfully.',

        'version': '1.0',

        'status': 'success',

    })


# CSRF Token

@never_cache
@ensure_csrf_cookie
@api_view(['GET'])
@permission_classes([AllowAny])
def csrf_token_api(request):

    return Response({

        'csrfToken': get_token(request._request)

    })


# Login API

@never_cache
@csrf_protect
@require_POST
def login_api(request):

    try:

        data = json.loads(request.body)

    except (ValueError, UnicodeDecodeError):

        return JsonResponse({

            'message': 'Invalid JSON data.'

        }, status=400)

    serializer = LoginSerializer(data=data)

    if not serializer.is_valid():

        return JsonResponse({

            'message': 'Invalid login details.',

            'errors': serializer.errors,

        }, status=400)

    username = serializer.validated_data['username']

    password = serializer.validated_data['password']

    user = authenticate(
        request,
        username=username,
        password=password
    )

    if user is None:

        return JsonResponse({

            'message': 'Invalid username or password.'

        }, status=401)

    with transaction.atomic():

        locked_user = User.objects.select_for_update().get(
            pk=user.pk
        )

        if (
            not locked_user.is_active
            or locked_user.password != user.password
            or locked_user.role not in [
                'admin', 'trainer', 'student'
            ]
        ):

            return JsonResponse({

                'message': 'Login is not permitted.'

            }, status=403)

        login(
            request,
            locked_user,
            backend=user.backend
        )

        # Student single-session protection

        if locked_user.role == 'student':

            if not request.session.session_key:

                request.session.save()

            locked_user.active_session_key = (
                request.session.session_key
            )

            locked_user.save(
                update_fields=['active_session_key']
            )

    return JsonResponse({

        'message': 'Login successful.',

        'user': UserSerializer(locked_user).data,

        'csrfToken': get_token(request),

    })


# Logout API

@never_cache
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_api(request):

    user = request.user

    session_key = request.session.session_key

    if user.role == 'student':

        User.objects.filter(

            pk=user.pk,

            active_session_key=session_key

        ).update(
            active_session_key=None
        )

    logout(request._request)

    return Response({

        'message': 'Logout successful.'

    })


# Current User API

@never_cache
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user_api(request):

    serializer = UserSerializer(request.user)

    return Response({

        'user': serializer.data

    })


# Admin Permission Test

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_access_api(request):

    return Response({

        'message': 'Admin access granted.',

        'role': request.user.role,

    })


# Trainer Permission Test

@never_cache
@api_view(['GET'])
@permission_classes([IsTrainer])
def trainer_access_api(request):

    return Response({

        'message': 'Trainer access granted.',

        'role': request.user.role,

    })


# Student Permission Test

@never_cache
@api_view(['GET'])
@permission_classes([IsStudent])
def student_access_api(request):

    return Response({

        'message': 'Student access granted.',

        'role': request.user.role,

    })