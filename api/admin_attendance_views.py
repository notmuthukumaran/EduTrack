from django.db import transaction, IntegrityError
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.cache import never_cache

from rest_framework.decorators import (
    api_view,
    permission_classes,
)
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from students.models import Student

from attendance.models import (
    Attendance,
    AttendanceCorrection,
)

from attendance.forms import AttendanceForm
from attendance.utils import attendance_snapshot

from .permissions import IsAdmin

from .attendance_serializers import (
    AttendanceSerializer,
    AttendanceCorrectionSerializer,
)


# Admin Attendance List and Create API

@never_cache
@api_view(['GET', 'POST'])
@permission_classes([IsAdmin])
def admin_attendance_list_create_api(request):

    if request.method == 'POST':

        try:

            with transaction.atomic():

                student_id = request.data.get('student')

                try:

                    student_id = int(student_id)

                except (TypeError, ValueError, OverflowError):

                    return Response({
                        'student': ['Select a valid student.']
                    }, status=400)

                if not 0 < student_id <= 9223372036854775807:

                    return Response({
                        'student': ['Select a valid student.']
                    }, status=400)

                student = Student.objects.select_for_update().filter(
                    id=student_id,
                    status='active',
                    user__is_active=True
                ).first()

                if not student:

                    return Response({
                        'student': ['Select an active student.']
                    }, status=400)

                form = AttendanceForm(request.data)

                if not form.is_valid():

                    return Response(
                        form.errors.get_json_data(),
                        status=400
                    )

                attendance = form.save()

                AttendanceCorrection.objects.create(

                    attendance=attendance,

                    corrected_by=request.user,

                    previous_data={},

                    updated_data=attendance_snapshot(
                        attendance
                    ),

                    reason=form.cleaned_data['reason']

                )

        except IntegrityError:

            return Response({
                'message': (
                    'Unable to save attendance. '
                    'Check whether a record already exists.'
                )
            }, status=409)

        return Response({

            'message': 'Attendance added successfully.',

            'attendance': AttendanceSerializer(
                attendance
            ).data

        }, status=201)

    # GET Attendance Records

    search = request.query_params.get(
        'search', ''
    ).strip()

    selected_date = request.query_params.get(
        'date',
        timezone.localdate().isoformat()
    )

    selected_status = request.query_params.get(
        'status', ''
    )

    lunch_status = request.query_params.get(
        'lunch_status', ''
    )

    records = Attendance.objects.select_related(
        'student',
        'student__user'
    ).all()

    if search:

        records = records.filter(

            Q(student__student_id__icontains=search) |

            Q(student__user__first_name__icontains=search) |

            Q(student__user__last_name__icontains=search)

        )

    if selected_date:

        try:

            valid_date = parse_date(selected_date)

        except ValueError:

            valid_date = None

        if not valid_date:

            return Response({
                'message': 'Invalid attendance date.'
            }, status=400)

        records = records.filter(
            date=valid_date
        )

    summary = {

        'total_records': records.count(),

        'present_count': records.filter(
            status='present'
        ).count(),

        'absent_count': records.filter(
            status='absent'
        ).count(),

        'leave_count': records.filter(
            status='leave'
        ).count(),

        'pending_lunch_count': records.filter(
            lunch_out__isnull=False,
            lunch_in__isnull=True
        ).count(),

    }

    if selected_status:

        if selected_status not in [
            'present', 'absent', 'leave'
        ]:

            return Response({
                'message': 'Invalid attendance status.'
            }, status=400)

        records = records.filter(
            status=selected_status
        )

    if lunch_status == 'pending':

        records = records.filter(
            lunch_out__isnull=False,
            lunch_in__isnull=True
        )

    elif lunch_status == 'completed':

        records = records.filter(
            lunch_out__isnull=False,
            lunch_in__isnull=False
        )

    elif lunch_status == 'not_required':

        records = records.filter(
            status='present',
            check_in__isnull=False,
            lunch_out__isnull=True,
            lunch_in__isnull=True
        )

    elif lunch_status:

        return Response({
            'message': 'Invalid lunch status.'
        }, status=400)

    records = records.order_by(
        '-date',
        'student__student_id',
        'id'
    )

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        records,
        request
    )

    serializer = AttendanceSerializer(
        page,
        many=True
    )

    response = paginator.get_paginated_response(
        serializer.data
    )

    response.data['summary'] = summary

    response.data['selected_date'] = selected_date

    return response


# Admin Attendance Detail and Correction API

@never_cache
@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAdmin])
def admin_attendance_detail_api(request, id):

    if request.method == 'GET':

        attendance = get_object_or_404(

            Attendance.objects.select_related(
                'student',
                'student__user'
            ),

            id=id

        )

        return Response(
            AttendanceSerializer(attendance).data
        )

    try:

        with transaction.atomic():

            existing = get_object_or_404(
                Attendance,
                id=id
            )

            student = get_object_or_404(
                Student.objects.select_for_update(),
                id=existing.student_id
            )

            attendance = get_object_or_404(

                Attendance.objects.select_for_update(),

                id=id,

                student=student

            )

            previous_data = attendance_snapshot(
                attendance
            )

            # Preserve existing fields during partial updates

            form_data = {

                'student': attendance.student_id,

                'date': attendance.date,

                'status': attendance.status,

                'check_in': attendance.check_in,

                'check_out': attendance.check_out,

                'lunch_out': attendance.lunch_out,

                'lunch_in': attendance.lunch_in,

                'morning_session': attendance.morning_session,

                'afternoon_session': attendance.afternoon_session,

                'remarks': attendance.remarks,

            }

            editable_fields = [
                'status',
                'check_in',
                'check_out',
                'lunch_out',
                'lunch_in',
                'morning_session',
                'afternoon_session',
                'remarks',
                'reason',
            ]

            for field in editable_fields:

                if field in request.data:

                    form_data[field] = request.data.get(
                        field
                    )

            form = AttendanceForm(
                form_data,
                instance=attendance
            )

            if not form.is_valid():

                return Response(
                    form.errors.get_json_data(),
                    status=400
                )

            updated_attendance = form.save(
                commit=False
            )

            # Remove old GPS coordinates when times change

            if 'check_in' in form.changed_data:

                updated_attendance.check_in_latitude = None

                updated_attendance.check_in_longitude = None

            if 'check_out' in form.changed_data:

                updated_attendance.check_out_latitude = None

                updated_attendance.check_out_longitude = None

            updated_data = attendance_snapshot(
                updated_attendance
            )

            if previous_data == updated_data:

                return Response({

                    'message': 'No attendance changes were made.',

                    'attendance': AttendanceSerializer(
                        updated_attendance
                    ).data

                })

            updated_attendance.save()

            AttendanceCorrection.objects.create(

                attendance=updated_attendance,

                corrected_by=request.user,

                previous_data=previous_data,

                updated_data=updated_data,

                reason=form.cleaned_data['reason']

            )

    except IntegrityError:

        return Response({
            'message': 'Unable to update attendance.'
        }, status=409)

    return Response({

        'message': 'Attendance updated successfully.',

        'attendance': AttendanceSerializer(
            updated_attendance
        ).data

    })


# Admin Attendance Correction History API

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def admin_attendance_corrections_api(request, id):

    attendance = get_object_or_404(

        Attendance.objects.select_related(
            'student',
            'student__user'
        ),

        id=id

    )

    corrections = AttendanceCorrection.objects.filter(

        attendance=attendance

    ).select_related(

        'corrected_by'

    ).order_by(

        '-corrected_at',
        '-id'

    )

    return Response({

        'attendance': AttendanceSerializer(
            attendance
        ).data,

        'total_corrections': corrections.count(),

        'corrections': AttendanceCorrectionSerializer(
            corrections,
            many=True
        ).data,

    })


# Available Students for Manual Attendance

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def available_attendance_students_api(request):

    selected_date = request.query_params.get(
        'date',
        timezone.localdate().isoformat()
    )

    try:

        attendance_date = parse_date(selected_date)

    except ValueError:

        attendance_date = None

    if not attendance_date:

        return Response({
            'message': 'Invalid attendance date.'
        }, status=400)

    if attendance_date > timezone.localdate():

        return Response({
            'message': 'Future attendance is not allowed.'
        }, status=400)

    existing_students = Attendance.objects.filter(

        date=attendance_date

    ).values_list(

        'student_id',
        flat=True

    )

    students = Student.objects.filter(

        status='active',

        user__is_active=True

    ).exclude(

        id__in=existing_students

    ).select_related(

        'user'

    ).order_by(

        'student_id'

    )

    return Response([

        {

            'id': student.id,

            'student_id': student.student_id,

            'full_name': (
                student.user.get_full_name()
                or student.user.username
            ),

        }

        for student in students

    ])