from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib import messages
from django.http import JsonResponse

from .models import User


class SingleSessionMiddleware:

    def __init__(self, get_response):

        self.get_response = get_response

    def __call__(self, request):

        if request.user.is_authenticated:

            user = request.user

            # Student single-session protection

            if user.role == 'student':

                active_session = User.objects.filter(
                    pk=user.pk
                ).values_list(
                    'active_session_key',
                    flat=True
                ).first()

                if active_session != request.session.session_key:

                    logout(request)

                    if request.path.startswith('/api/'):

                        return JsonResponse({

                            'message': (
                                'Your session has expired or '
                                'your account was logged in '
                                'on another device.'
                            ),

                            'code': 'session_expired',

                        }, status=401)

                    messages.warning(
                        request,
                        'Your session has expired or your '
                        'account was logged in on another device.'
                    )

                    return redirect('login')

            # Mandatory password change

            if user.must_change_password:

                allowed_paths = {

                    '/api/auth/me/',
                    '/api/auth/csrf/',
                    '/api/auth/logout/',
                    '/api/auth/change-password/',
                    '/api/settings/branding/',

                }

                if request.path not in allowed_paths:

                    if request.path.startswith('/api/'):

                        return JsonResponse({

                            'message': (
                                'You must change your temporary '
                                'password before continuing.'
                            ),

                            'code': 'password_change_required',

                        }, status=403)

                    logout(request)

                    messages.warning(
                        request,
                        'Please use the EduTrack portal '
                        'to change your temporary password.'
                    )

                    return redirect('login')

        return self.get_response(request)