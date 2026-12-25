import time
from attendance.qr_utils import (
    generate_qr_token,
    generate_qr_image,
    verify_qr_token,
    get_qr_interval,
)
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.db import transaction, IntegrityError
from institute_settings.models import InstituteSettings
from .attendance_serializers import LunchAttendanceSerializer
from attendance.models import Attendance

from leaves.attendance_utils import get_approved_leave

from .attendance_serializers import AttendanceSerializer
from rest_framework.decorators import (
    api_view,
    permission_classes,
)

from rest_framework.response import Response
from rest_framework import status

from students.models import Student

from attendance.models import InstituteLocation

from attendance.utils import verify_gps


from .permissions import IsAdmin, IsStudent

from .attendance_serializers import (
    GPSVerificationSerializer,
    AttendanceActionSerializer,
    InstituteLocationSerializer,
)


# Attendance Configuration API

@never_cache
@api_view(['GET'])
@permission_classes([IsStudent])
def attendance_config_api(request):

    student = Student.objects.filter(
        user=request.user,
        status='active'
    ).first()

    if not student:

        return Response(
            {
                'message': 'Active student profile required.'
            },
            status=status.HTTP_403_FORBIDDEN
        )

    institute = InstituteLocation.objects.filter(
        is_active=True
    ).first()

    config = InstituteSettings.get_settings()

    return Response({

        'location_configured': institute is not None,

        'institute_name': config.institute_name,

        'radius': institute.radius if institute else None,

        'check_in_method': config.check_in_method,

        'check_out_method': config.check_out_method,

        'check_in_qr_required': (
            config.check_in_method == 'gps_qr'
        ),

        'check_out_qr_required': (
            config.check_out_method == 'gps_qr'
        ),

        'qr_required': (
            config.check_in_method == 'gps_qr'
            or config.check_out_method == 'gps_qr'
        ),

        'maximum_gps_accuracy': config.gps_accuracy_limit,

        'qr_refresh_interval': config.qr_refresh_interval,

        'lunch_start_time': config.lunch_start_time.isoformat(),

        'lunch_end_time': config.lunch_end_time.isoformat(),

        'morning_session_name': config.morning_session_name,

        'afternoon_session_name': config.afternoon_session_name,

        'date': timezone.localdate(),

        'server_time': timezone.localtime().isoformat(),

    })

# Student GPS Verification API

@never_cache
@api_view(['POST'])
@permission_classes([IsStudent])
def verify_attendance_gps_api(request):

    if not Student.objects.filter(
        user=request.user,
        status='active'
    ).exists():

        return Response(
            {
                'success': False,
                'message': 'Active student profile required.'
            },
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = GPSVerificationSerializer(
        data=request.data
    )

    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data

    success, message = verify_gps(
        data['latitude'],
        data['longitude'],
        data['accuracy']
    )

    return Response(
        {
            'success': success,
            'message': message
        },
        status=(
            status.HTTP_200_OK
            if success
            else status.HTTP_400_BAD_REQUEST
        )
    )


# Admin Institute Location API

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def attendance_location_api(request):

    institute = InstituteLocation.objects.filter(
        is_active=True
    ).first()

    if not institute:

        return Response(
            {
                'message': 'Institute location is not configured.'
            },
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = InstituteLocationSerializer(institute)

    return Response(serializer.data)


# Admin Rotating QR Generation API

@never_cache
@api_view(['GET'])
@permission_classes([IsAdmin])
def attendance_qr_api(request):

    interval = get_qr_interval()
    started_at = time.time()
    token = generate_qr_token(now=started_at, interval=interval)

    if not token:

        return Response(
            {
                'success': False,
                'message': 'Institute location is not configured.'
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    image = generate_qr_image(token)

    # Countdown corresponds to the slot that was signed.
    expires_at = (int(started_at) // interval + 1) * interval
    remaining_seconds = max(0, expires_at - time.time())

    return Response({

        'success': True,

        'image': image,

        'remaining_seconds': remaining_seconds,

        'interval': interval,

    })


# Student QR and GPS Verification API

@never_cache
@api_view(['POST'])
@permission_classes([IsStudent])
def verify_attendance_qr_api(request):

    if not Student.objects.filter(
        user=request.user,
        status='active'
    ).exists():

        return Response(
            {
                'success': False,
                'message': 'Active student profile required.'
            },
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = AttendanceActionSerializer(
        data=request.data
    )

    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data

    token = data.get('qr_token')

    if not token:

        return Response(
            {
                'success': False,
                'message': 'QR token is required.'
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    qr_valid, qr_message = verify_qr_token(token)

    if not qr_valid:

        return Response(
            {
                'success': False,
                'message': qr_message
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    gps_valid, gps_message = verify_gps(
        data['latitude'],
        data['longitude'],
        data['accuracy']
    )

    if not gps_valid:

        return Response(
            {
                'success': False,
                'message': gps_message
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    return Response({

        'success': True,

        'message': 'QR and GPS verification successful.',

    })
# Common Attendance Verification

def validate_attendance_action(data, action):

    config = InstituteSettings.get_settings()

    if action == 'check-in':

        method = config.check_in_method

    elif action == 'check-out':

        method = config.check_out_method

    else:

        return False, 'Invalid attendance action.'

    if method == 'gps_qr':

        token = data.get('qr_token')

        if not token:

            return False, 'QR token is required.'

        qr_valid, qr_message = verify_qr_token(token)

        if not qr_valid:

            return False, qr_message

    return verify_gps(
        data['latitude'],
        data['longitude'],
        data['accuracy']
    )
# Student Today's Attendance API

@never_cache
@api_view(['GET'])
@permission_classes([IsStudent])
def student_today_attendance_api(request):

    student = Student.objects.filter(
        user=request.user,
        status='active'
    ).first()

    if not student:

        return Response(
            {
                'message': 'Active student profile required.'
            },
            status=403
        )

    today = timezone.localdate()

    attendance = Attendance.objects.filter(
        student=student,
        date=today
    ).first()

    approved_leave = get_approved_leave(
        student,
        today
    )

    config = InstituteSettings.get_settings()

    return Response({

        'date': today,

        'student_id': student.student_id,

        'student_name': (
            student.user.get_full_name()
            or student.user.username
        ),

        'approved_leave': bool(approved_leave),

        'attendance': (
            AttendanceSerializer(attendance).data
            if attendance else None
        ),

        'qr_required': (
            config.check_in_method == 'gps_qr'
            or config.check_out_method == 'gps_qr'
        ),

        'check_in_qr_required': config.check_in_method == 'gps_qr',

        'check_out_qr_required': config.check_out_method == 'gps_qr',

        'server_time': timezone.localtime().isoformat(),

    })
# Student Check-in API

@never_cache
@api_view(['POST'])
@permission_classes([IsStudent])
def attendance_check_in_api(request):

    serializer = AttendanceActionSerializer(
        data=request.data
    )

    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data

    try:

        with transaction.atomic():

            student = Student.objects.select_for_update().filter(
                user=request.user,
                status='active'
            ).first()

            if not student:

                return Response(
                    {
                        'success': False,
                        'message': 'Active student profile required.'
                    },
                    status=403
                )

            now = timezone.now()

            today = timezone.localtime(now).date()

            approved_leave = get_approved_leave(
                student,
                today
            )

            if approved_leave:

                return Response(
                    {
                        'success': False,
                        'message': 'You are on approved leave today.',
                        'leave_id': approved_leave.id
                    },
                    status=400
                )

            if Attendance.objects.filter(
                student=student,
                date=today
            ).exists():

                return Response(
                    {
                        'success': False,
                        'message': 'An attendance record already exists for today.'
                    },
                    status=409
                )

            valid, message = validate_attendance_action(
                data, 'check-in'
            )
            

            if not valid:

                return Response(
                    {
                        'success': False,
                        'message': message
                    },
                    status=400
                )

            attendance = Attendance.objects.create(

                student=student,

                date=today,

                check_in=now,

                check_in_latitude=data['latitude'],

                check_in_longitude=data['longitude'],

                status='present'

            )

    except IntegrityError:

        return Response(
            {
                'success': False,
                'message': 'Unable to record attendance. Refresh and try again.'
            },
            status=409
        )

    return Response(
        {
            'success': True,

            'message': 'Check-in recorded successfully.',

            'attendance': AttendanceSerializer(
                attendance
            ).data
        },
        status=201
    )
# Student Check-out API

@never_cache
@api_view(['POST'])
@permission_classes([IsStudent])
def attendance_check_out_api(request):

    serializer = AttendanceActionSerializer(
        data=request.data
    )

    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data

    with transaction.atomic():

        student = Student.objects.select_for_update().filter(
            user=request.user,
            status='active'
        ).first()

        if not student:

            return Response(
                {
                    'success': False,
                    'message': 'Active student profile required.'
                },
                status=403
            )

        now = timezone.now()

        today = timezone.localtime(now).date()

        attendance = Attendance.objects.select_for_update().filter(
            student=student,
            date=today
        ).first()

        if not attendance or not attendance.check_in:

            return Response(
                {
                    'success': False,
                    'message': 'Please mark check-in first.'
                },
                status=400
            )

        if attendance.status != 'present':

            return Response(
                {
                    'success': False,
                    'message': 'Invalid attendance status.'
                },
                status=400
            )

        if attendance.check_out:

            return Response(
                {
                    'success': False,
                    'message': 'Check-out already recorded.'
                },
                status=409
            )

        if attendance.lunch_out and not attendance.lunch_in:

            return Response(
                {
                    'success': False,
                    'message': 'Please mark lunch return first.'
                },
                status=400
            )

        valid, message = validate_attendance_action(
            data, 'check-out'
        )

        if not valid:

            return Response(
                {
                    'success': False,
                    'message': message
                },
                status=400
            )

        if now < attendance.check_in:

            return Response(
                {
                    'success': False,
                    'message': 'Invalid check-out time.'
                },
                status=400
            )

        if attendance.lunch_in and now < attendance.lunch_in:

            return Response(
                {
                    'success': False,
                    'message': 'Check-out cannot be before lunch return.'
                },
                status=400
            )

        attendance.check_out = now

        attendance.check_out_latitude = data['latitude']

        attendance.check_out_longitude = data['longitude']

        attendance.save(
            update_fields=[
                'check_out',
                'check_out_latitude',
                'check_out_longitude',
                'updated_at'
            ]
        )

    return Response({

        'success': True,

        'message': 'Check-out recorded successfully.',

        'attendance': AttendanceSerializer(
            attendance
        ).data

    })
# Student Lunch Out API

@never_cache
@api_view(['POST'])
@permission_classes([IsStudent])
def attendance_lunch_out_api(request):

    serializer = LunchAttendanceSerializer(
        data=request.data
    )

    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data

    with transaction.atomic():

        student = Student.objects.select_for_update().filter(
            user=request.user,
            status='active'
        ).first()

        if not student:

            return Response({
                'success': False,
                'message': 'Active student profile required.'
            }, status=403)

        now = timezone.localtime()

        today = now.date()

        attendance = Attendance.objects.select_for_update().filter(
            student=student,
            date=today
        ).first()

        if not attendance or not attendance.check_in:

            return Response({
                'success': False,
                'message': 'Please mark check-in first.'
            }, status=400)

        if attendance.status != 'present':

            return Response({
                'success': False,
                'message': 'Invalid attendance status.'
            }, status=400)

        if attendance.check_out:

            return Response({
                'success': False,
                'message': 'Daily attendance already completed.'
            }, status=400)

        if attendance.lunch_out:

            return Response({
                'success': False,
                'message': 'Lunch out already recorded.'
            }, status=409)

        config = InstituteSettings.get_settings()

        lunch_start = config.lunch_start_time

        lunch_end = config.lunch_end_time

        if not lunch_start <= now.time() < lunch_end:

            return Response({
                'success': False,
                'message': (
                    f'Lunch out is allowed only between '
                    f'{lunch_start.strftime("%I:%M %p")} and '
                    f'{lunch_end.strftime("%I:%M %p")}.'
                )
            }, status=400)

        if now < attendance.check_in:

            return Response({
                'success': False,
                'message': 'Invalid lunch out time.'
            }, status=400)

        gps_valid, gps_message = verify_gps(
            data['latitude'],
            data['longitude'],
            data['accuracy']
        )

        if not gps_valid:

            return Response({
                'success': False,
                'message': gps_message
            }, status=400)

        attendance.lunch_out = now

        attendance.save(
            update_fields=[
                'lunch_out',
                'updated_at'
            ]
        )

    return Response({

        'success': True,

        'message': 'Lunch out recorded successfully.',

        'attendance': AttendanceSerializer(
            attendance
        ).data

    })
# Student Lunch Return API

@never_cache
@api_view(['POST'])
@permission_classes([IsStudent])
def attendance_lunch_return_api(request):

    serializer = LunchAttendanceSerializer(
        data=request.data
    )

    serializer.is_valid(raise_exception=True)

    data = serializer.validated_data

    with transaction.atomic():

        student = Student.objects.select_for_update().filter(
            user=request.user,
            status='active'
        ).first()

        if not student:

            return Response({
                'success': False,
                'message': 'Active student profile required.'
            }, status=403)

        now = timezone.localtime()

        today = now.date()

        attendance = Attendance.objects.select_for_update().filter(
            student=student,
            date=today
        ).first()

        if not attendance or not attendance.check_in:

            return Response({
                'success': False,
                'message': 'Please mark check-in first.'
            }, status=400)

        if attendance.status != 'present':

            return Response({
                'success': False,
                'message': 'Invalid attendance status.'
            }, status=400)

        if attendance.check_out:

            return Response({
                'success': False,
                'message': 'Daily attendance already completed.'
            }, status=400)

        if not attendance.lunch_out:

            return Response({
                'success': False,
                'message': 'Please mark lunch out first.'
            }, status=400)

        if attendance.lunch_in:

            return Response({
                'success': False,
                'message': 'Lunch return already recorded.'
            }, status=409)

        gps_valid, gps_message = verify_gps(
            data['latitude'],
            data['longitude'],
            data['accuracy']
        )

        if not gps_valid:

            return Response({
                'success': False,
                'message': gps_message
            }, status=400)

        if now < attendance.lunch_out:

            return Response({
                'success': False,
                'message': 'Invalid lunch return time.'
            }, status=400)

        attendance.lunch_in = now

        attendance.save(
            update_fields=[
                'lunch_in',
                'updated_at'
            ]
        )

    return Response({

        'success': True,

        'message': 'Lunch return recorded successfully.',

        'attendance': AttendanceSerializer(
            attendance
        ).data

    })