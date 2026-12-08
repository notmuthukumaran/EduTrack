from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.views.decorators.http import require_POST
import time

from django.conf import settings
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from .qr_utils import generate_qr_token, generate_qr_image

from students.models import Student
from .utils import verify_gps


# Student Attendance Page
@login_required
def student_attendance(request):

    if request.user.role != 'student':

        return HttpResponseForbidden()

    student = Student.objects.filter(
        user=request.user,
        status='active'
    ).first()

    if not student:

        return HttpResponseForbidden(
            'Active student profile required.'
        )

    return render(
        request,
        'attendance/student_attendance.html',
        {'student': student}
    )


# Verify Student GPS Location
@login_required
@require_POST
def verify_student_location(request):

    if request.user.role != 'student':

        return JsonResponse({
            'success': False,
            'message': 'Access denied.'
        }, status=403)

    if not Student.objects.filter(
        user=request.user,
        status='active'
    ).exists():

        return JsonResponse({
            'success': False,
            'message': 'Active student profile required.'
        }, status=403)

    latitude = request.POST.get('latitude')
    longitude = request.POST.get('longitude')
    accuracy = request.POST.get('accuracy')

    success, message = verify_gps(
        latitude,
        longitude,
        accuracy
    )

    return JsonResponse({
        'success': success,
        'message': message
    })
# Admin QR Code Page
@login_required
@never_cache
def attendance_qr(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    return render(
        request,
        'attendance/attendance_qr.html'
    )


# Generate Rotating QR Code
@login_required
@require_GET
@never_cache
def get_attendance_qr(request):

    if request.user.role != 'admin':

        return JsonResponse({
            'success': False,
            'message': 'Access denied.'
        }, status=403)

    token = generate_qr_token()

    if not token:

        return JsonResponse({
            'success': False,
            'message': 'Institute location is not configured.'
        }, status=400)

    image = generate_qr_image(token)

    interval = settings.ATTENDANCE_QR_INTERVAL

    remaining_seconds = interval - (
        time.time() % interval
    )

    return JsonResponse({

        'success': True,

        'image': image,

        'remaining_seconds': remaining_seconds

    })