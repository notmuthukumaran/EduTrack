
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache


@never_cache
def login_lockout(
    request,
    response=None,
    credentials=None,
    *args,
    **kwargs
):

    message = (
        'Too many failed login attempts. '
        'Please try again later.'
    )

    # React REST API response

    if request.path.startswith('/api/'):

        return JsonResponse({

            'message': message,

            'code': 'login_locked',

        }, status=429)


    # Django HTML response

    return render(

        request,

        'accounts/login_locked.html',

        {

            'message': message,

        },

        status=429

    )
