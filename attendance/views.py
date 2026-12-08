from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.views.decorators.http import require_POST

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