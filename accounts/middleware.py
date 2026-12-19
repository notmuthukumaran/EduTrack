from django.conf import settings
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib import messages
from django.http import JsonResponse
from django.urls import resolve, Resolver404

from .models import User


class SingleSessionMiddleware:

    def __init__(self, get_response):

        self.get_response = get_response


    def is_frontend_request(self, request):

        if not settings.SERVE_REACT:

            return False

        if request.method not in ('GET', 'HEAD'):

            return False

        try:

            match = resolve(request.path_info)

        except Resolver404:

            return False

        from config.frontend_views import react_frontend

        return match.func == react_frontend


    def __call__(self, request):

        if request.user.is_authenticated:

            user = request.user


            # ==========================================
            # Student Single-Session Protection
            # ==========================================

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


                    if self.is_frontend_request(request):

                        return self.get_response(request)


                    messages.warning(

                        request,

                        'Your session has expired or your '
                        'account was logged in on another device.'

                    )

                    return redirect('login')


            # ==========================================
            # Mandatory Password Change
            # ==========================================

            if user.must_change_password:

                allowed_paths = {

                    '/api/auth/me/',

                    '/api/auth/csrf/',

                    '/api/auth/logout/',

                    '/api/auth/change-password/',

                    '/api/settings/branding/',

                }


                if request.path in allowed_paths:

                    return self.get_response(request)


                # Allow the React application shell.
                # Protected API endpoints remain restricted.

                if self.is_frontend_request(request):

                    return self.get_response(request)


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