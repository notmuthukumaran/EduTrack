from django.conf import settings
from django.http import FileResponse, HttpResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe


# ==================================================
# React Frontend
# ==================================================

@never_cache
@require_safe
def react_frontend(request, route=None):

    index_file = settings.FRONTEND_DIST / 'index.html'

    if not index_file.is_file():

        return HttpResponse(
            'EduTrack frontend has not been built.',
            status=503
        )

    return FileResponse(

        index_file.open('rb'),

        content_type='text/html',

    )