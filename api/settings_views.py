from django.db import transaction
from django.core.exceptions import ValidationError
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
    parser_classes,
)
from rest_framework.permissions import AllowAny
from rest_framework.parsers import (
    JSONParser,
    MultiPartParser,
    FormParser,
)
from rest_framework.response import Response

from institute_settings.models import InstituteSettings
from attendance.models import InstituteLocation

from .permissions import IsAdmin

from .settings_serializers import (
    InstituteSettingsSerializer,
    InstituteBrandingSerializer,
    InstituteLocationSerializer,
)


@never_cache
@api_view(['GET'])
@permission_classes([AllowAny])
def institute_branding_api(request):

    config = InstituteSettings.get_settings()

    serializer = InstituteBrandingSerializer(
        config,
        context={'request': request}
    )

    return Response(serializer.data)


@never_cache
@api_view(['GET', 'PATCH'])
@permission_classes([IsAdmin])
@parser_classes([
    JSONParser,
    MultiPartParser,
    FormParser,
])
def institute_settings_api(request):

    config = InstituteSettings.get_settings()

    if request.method == 'PATCH':

        try:

            with transaction.atomic():

                config = (
                    InstituteSettings.objects
                    .select_for_update()
                    .get(pk=config.pk)
                )

                serializer = InstituteSettingsSerializer(
                    config,
                    data=request.data,
                    partial=True,
                    context={'request': request}
                )

                serializer.is_valid(raise_exception=True)

                config = serializer.save(
                    updated_by=request.user
                )

                InstituteLocation.objects.filter(
                    is_active=True
                ).update(
                    institute_name=config.institute_name
                )

        except ValidationError as error:

            return Response(
                {
                    'message': 'Invalid institute settings.',
                    'errors': (
                        error.message_dict
                        if hasattr(error, 'message_dict')
                        else error.messages
                    ),
                },
                status=400
            )

    location = InstituteLocation.objects.filter(
        is_active=True
    ).first()

    return Response({
        'settings': InstituteSettingsSerializer(
            config,
            context={'request': request}
        ).data,

        'location': (
            InstituteLocationSerializer(location).data
            if location else None
        ),
    })


@never_cache
@api_view(['GET', 'PATCH'])
@permission_classes([IsAdmin])
def institute_location_api(request):

    config = InstituteSettings.get_settings()

    if request.method == 'PATCH':

        try:

            with transaction.atomic():

                config = (
                    InstituteSettings.objects
                    .select_for_update()
                    .get(pk=config.pk)
                )

                location = (
                    InstituteLocation.objects
                    .select_for_update()
                    .filter(is_active=True)
                    .first()
                )

                serializer = InstituteLocationSerializer(
                    location,
                    data=request.data,
                    partial=location is not None
                )

                serializer.is_valid(raise_exception=True)

                location = serializer.save(
                    institute_name=config.institute_name,
                    is_active=True
                )

                location.full_clean()

        except ValidationError as error:

            return Response(
                {
                    'message': 'Invalid institute location.',
                    'errors': (
                        error.message_dict
                        if hasattr(error, 'message_dict')
                        else error.messages
                    ),
                },
                status=400
            )

    else:

        location = InstituteLocation.objects.filter(
            is_active=True
        ).first()

    return Response({
        'location': (
            InstituteLocationSerializer(location).data
            if location else None
        ),
    })