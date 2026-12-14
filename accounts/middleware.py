from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib import messages
from .models import User
from django.http import JsonResponse

class SingleSessionMiddleware:

    def __init__(self, get_response):

        self.get_response = get_response

    def __call__(self, request):

        if request.user.is_authenticated:

            if request.user.role == 'student':

                active_session = User.objects.filter(
                    pk=request.user.pk
                ).values_list(
                    'active_session_key',
                    flat=True
                ).first()

                if active_session != request.session.session_key:

                    logout(request)

                    messages.warning(
                        request,
                        'Your session has expired or your '
                        'account was logged in on another device.'
                    )
                if request.path.startswith('/api/'):

                    return JsonResponse({

        'message': (
            'Your session has expired or '
            'your account was logged in on another device.'
        ),

        'code': 'session_expired',

    }, status=401)

                    return redirect('login')

        return self.get_response(request)