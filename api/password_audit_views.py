from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)

from rest_framework.response import Response

from accounts.models import PasswordAuditLog

from .permissions import IsAdmin


@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def password_audit_history_api(request):

    logs = PasswordAuditLog.objects.select_related(
        'user',
        'performed_by'
    ).order_by(
        '-created_at',
        '-id'
    )

    # Summary

    summary = logs.aggregate(

        total=Count('id'),

        changed=Count(
            'id',
            filter=Q(action='changed')
        ),

        reset=Count(
            'id',
            filter=Q(action='reset')
        ),

    )

    # Filters

    search = request.query_params.get(
        'search', ''
    ).strip()

    role = request.query_params.get(
        'role', ''
    )

    action = request.query_params.get(
        'action', ''
    )

    if search:

        logs = logs.filter(

            Q(user__username__icontains=search)
            | Q(user__first_name__icontains=search)
            | Q(user__last_name__icontains=search)
            | Q(performed_by__username__icontains=search)
            | Q(performed_by__first_name__icontains=search)
            | Q(performed_by__last_name__icontains=search)

        )

    if role in ['admin', 'student', 'trainer']:

        logs = logs.filter(
            user__role=role
        )

    if action in ['changed', 'reset']:

        logs = logs.filter(
            action=action
        )

    # Pagination

    paginator = Paginator(logs, 10)

    page = paginator.get_page(
        request.query_params.get('page', 1)
    )

    # Serialize audit records

    results = []

    for log in page:

        results.append({

            'id': log.id,

            'username': log.user.username,

            'full_name': (
                log.user.get_full_name()
                or log.user.username
            ),

            'role': log.user.role,

            'action': log.action,

            'action_display': log.get_action_display(),

            'performed_by': (
                log.performed_by.get_full_name()
                or log.performed_by.username
            ),

            'performed_by_username': (
                log.performed_by.username
            ),

            'created_at': log.created_at.isoformat(),

        })

    return Response({

        'summary': summary,

        'results': results,

        'pagination': {

            'current_page': page.number,

            'total_pages': paginator.num_pages,

            'total_records': paginator.count,

            'has_next': page.has_next(),

            'has_previous': page.has_previous(),

        },

    })