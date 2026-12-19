
from django.http import (
    FileResponse,
    Http404,
    HttpResponseForbidden,
)

from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .models import InstituteSettings


@never_cache
@require_safe
def private_media_view(request, file_path):

    # Administrator Permission

    if not (
        request.user.is_authenticated
        and request.user.is_active
        and request.user.role == 'admin'
    ):

        return HttpResponseForbidden(
            'You do not have permission to access this file.'
        )


    # Retrieve Institute Configuration

    config = InstituteSettings.objects.filter(
        singleton_id=1
    ).first()

    if config is None:

        raise Http404('File not found.')


    # Only Current Authorized Files

    private_fields = [
        config.authorized_signature,
        config.institute_seal,
    ]

    selected_file = None

    for field in private_fields:

        if field and field.name == file_path:

            selected_file = field

            break


    if selected_file is None:

        raise Http404('File not found.')


    # Open Protected File

    try:

        file_handle = selected_file.open('rb')

    except (FileNotFoundError, OSError):

        raise Http404('File not found.')


    response = FileResponse(file_handle)

    response['X-Content-Type-Options'] = 'nosniff'

    response['Cache-Control'] = (
        'private, no-store, no-cache, must-revalidate'
    )

    return response
