import time
from datetime import datetime

from institute_settings.models import InstituteSettings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction, IntegrityError
from django.db.models import Count, Q
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from students.models import Student
from leaves.attendance_utils import get_approved_leave
from .forms import AttendanceForm
from .models import Attendance, AttendanceCorrection
from .qr_utils import generate_qr_token, generate_qr_image, verify_qr_token, get_qr_interval
from .utils import verify_gps, attendance_snapshot


# Student Attendance Page
@login_required
@never_cache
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

    today = timezone.localdate()

    attendance = Attendance.objects.filter(
        student=student,
        date=today
    ).first()

    return render(
        request,
        'attendance/student_attendance.html',
        {
            'student': student,
            'attendance': attendance,
            'today': today,
            'approved_leave': get_approved_leave(student, today)
        }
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

    interval = get_qr_interval()

    remaining_seconds = interval - (
        time.time() % interval
    )

    return JsonResponse({

        'success': True,

        'image': image,

        'remaining_seconds': remaining_seconds

    })
@login_required
@require_POST
def attendance_check_in(request):

    if request.user.role != 'student':

        return JsonResponse({
            'success': False,
            'message': 'Access denied.'
        }, status=403)

    student = Student.objects.filter(
        user=request.user,
        status='active'
    ).first()

    if not student:

        return JsonResponse({
            'success': False,
            'message': 'Active student profile required.'
        }, status=403)

    token = request.POST.get('qr_token')

    latitude = request.POST.get('latitude')

    longitude = request.POST.get('longitude')

    accuracy = request.POST.get('accuracy')

    today = timezone.localdate()

    if InstituteSettings.get_settings().check_in_method == 'gps_qr':
        qr_valid, qr_message = verify_qr_token(token)

        if not qr_valid:

            return JsonResponse({
                'success': False,
                'message': qr_message
            })

    gps_valid, gps_message = verify_gps(
        latitude,
        longitude,
        accuracy
    )

    if not gps_valid:

        return JsonResponse({
            'success': False,
            'message': gps_message
        })

    now = timezone.now()

    try:

        with transaction.atomic():

            student = Student.objects.select_for_update().filter(
                id=student.id, status='active'
            ).first()

            if not student:
                return JsonResponse({
                    'success': False,
                    'message': 'Active student profile required.'
                }, status=403)

            now = timezone.now()
            today = timezone.localtime(now).date()

            approved_leave = get_approved_leave(student, today)

            if approved_leave:
                return JsonResponse({
                    'success': False,
                    'message': 'You cannot mark attendance today because you are on approved leave.',
                    'leave_id': approved_leave.id
                }, status=400)

            if Attendance.objects.filter(
                student=student,
                date=today
            ).exists():

                return JsonResponse({
                    'success': False,
                    'message': 'An attendance record already exists for today.'
                })

            Attendance.objects.create(

                student=student,

                date=today,

                check_in=now,

                check_in_latitude=round(float(latitude), 6),

                check_in_longitude=round(float(longitude), 6),

                status='present'

            )

    except IntegrityError:

        if Attendance.objects.filter(
            student=student,
            date=today
        ).exists():

            return JsonResponse({
                'success': False,
                'message': 'Attendance already recorded for today.'
            })

        raise

    return JsonResponse({

        'success': True,

        'message': 'Attendance marked successfully.',

        'check_in': timezone.localtime(now).strftime(
            '%I:%M:%S %p'
        )

    })
@login_required
@require_POST
def attendance_check_out(request):

    if request.user.role != 'student':

        return JsonResponse({
            'success': False,
            'message': 'Access denied.'
        }, status=403)

    student = Student.objects.filter(
        user=request.user,
        status='active'
    ).first()

    if not student:

        return JsonResponse({
            'success': False,
            'message': 'Active student profile required.'
        }, status=403)

    token = request.POST.get('qr_token')
    latitude = request.POST.get('latitude')
    longitude = request.POST.get('longitude')
    accuracy = request.POST.get('accuracy')

    today = timezone.localdate()

    with transaction.atomic():

        student = Student.objects.select_for_update().filter(
            id=student.id, status='active'
        ).first()

        if not student:
            return JsonResponse({
                'success': False,
                'message': 'Active student profile required.'
            }, status=403)

        today = timezone.localdate()

        attendance = Attendance.objects.select_for_update().filter(
            student=student,
            date=today
        ).first()

        if not attendance or not attendance.check_in:

            return JsonResponse({
                'success': False,
                'message': 'Please mark check-in first.'
            })

        if attendance.status != 'present':

            return JsonResponse({
                'success': False,
                'message': 'Invalid attendance status.'
            })

        if attendance.check_out:

            return JsonResponse({
                'success': False,
                'message': 'Check-out already recorded.'
            })

        if attendance.lunch_out and not attendance.lunch_in:

            return JsonResponse({
                'success': False,
                'message': 'Please mark lunch return first.'
            })

        if InstituteSettings.get_settings().check_out_method == 'gps_qr':
            qr_valid, qr_message = verify_qr_token(token)

            if not qr_valid:

                return JsonResponse({
                    'success': False,
                    'message': qr_message
                })

        gps_valid, gps_message = verify_gps(
            latitude,
            longitude,
            accuracy
        )

        if not gps_valid:

            return JsonResponse({
                'success': False,
                'message': gps_message
            })

        now = timezone.now()

        if now < attendance.check_in:

            return JsonResponse({
                'success': False,
                'message': 'Invalid check-out time.'
            })

        attendance.check_out = now

        attendance.check_out_latitude = round(
            float(latitude), 6
        )

        attendance.check_out_longitude = round(
            float(longitude), 6
        )

        attendance.save()

    return JsonResponse({

        'success': True,

        'message': 'Check-out recorded successfully.',

        'check_out': timezone.localtime(now).strftime(
            '%I:%M:%S %p'
        )

    })
@login_required
@require_POST
def lunch_out(request):

    if request.user.role != 'student':

        return JsonResponse({
            'success': False,
            'message': 'Access denied.'
        }, status=403)

    student = Student.objects.filter(
        user=request.user,
        status='active'
    ).first()

    if not student:

        return JsonResponse({
            'success': False,
            'message': 'Active student profile required.'
        }, status=403)

    today = timezone.localdate()

    with transaction.atomic():

        student = Student.objects.select_for_update().filter(
            id=student.id, status='active'
        ).first()

        if not student:
            return JsonResponse({
                'success': False,
                'message': 'Active student profile required.'
            }, status=403)

        today = timezone.localdate()

        attendance = Attendance.objects.select_for_update().filter(
            student=student,
            date=today
        ).first()

        if not attendance or not attendance.check_in:

            return JsonResponse({
                'success': False,
                'message': 'Please mark attendance check-in first.'
            })

        if attendance.status != 'present':

            return JsonResponse({
                'success': False,
                'message': 'Invalid attendance status.'
            })

        if attendance.check_out:

            return JsonResponse({
                'success': False,
                'message': 'Daily attendance already completed.'
            })

        if attendance.lunch_out:

            return JsonResponse({
                'success': False,
                'message': 'Lunch out already recorded.'
            })

        now = timezone.localtime()

        config = InstituteSettings.get_settings()
        lunch_start = config.lunch_start_time
        lunch_end = config.lunch_end_time

        if not lunch_start <= now.time() < lunch_end:

            return JsonResponse({
                'success': False,
                'message': (f'Lunch out is allowed only between {lunch_start:%I:%M %p} and {lunch_end:%I:%M %p}.')
            })

        if now < attendance.check_in:

            return JsonResponse({
                'success': False,
                'message': 'Invalid lunch out time.'
            })

        gps_valid, gps_message = verify_gps(
            request.POST.get('latitude'),
            request.POST.get('longitude'),
            request.POST.get('accuracy')
        )
        if not gps_valid:
            return JsonResponse({
                'success': False,
                'message': gps_message
            }, status=400)

        attendance.lunch_out = now

        attendance.save(
            update_fields=['lunch_out', 'updated_at']
        )

    return JsonResponse({
        'success': True,
        'message': 'Lunch out recorded successfully.'
    })
@login_required
@require_POST
def lunch_return(request):

    if request.user.role != 'student':

        return JsonResponse({
            'success': False,
            'message': 'Access denied.'
        }, status=403)

    student = Student.objects.filter(
        user=request.user,
        status='active'
    ).first()

    if not student:

        return JsonResponse({
            'success': False,
            'message': 'Active student profile required.'
        }, status=403)

    today = timezone.localdate()

    with transaction.atomic():

        student = Student.objects.select_for_update().filter(
            id=student.id, status='active'
        ).first()

        if not student:
            return JsonResponse({
                'success': False,
                'message': 'Active student profile required.'
            }, status=403)

        today = timezone.localdate()

        attendance = Attendance.objects.select_for_update().filter(
            student=student,
            date=today
        ).first()

        if not attendance or not attendance.check_in:

            return JsonResponse({
                'success': False,
                'message': 'Please mark attendance check-in first.'
            })

        if attendance.status != 'present':

            return JsonResponse({
                'success': False,
                'message': 'Invalid attendance status.'
            })

        if attendance.check_out:

            return JsonResponse({
                'success': False,
                'message': 'Daily attendance already completed.'
            })

        if not attendance.lunch_out:

            return JsonResponse({
                'success': False,
                'message': 'Please mark lunch out first.'
            })

        if attendance.lunch_in:

            return JsonResponse({
                'success': False,
                'message': 'Lunch return already recorded.'
            })

        latitude = request.POST.get('latitude')
        longitude = request.POST.get('longitude')
        accuracy = request.POST.get('accuracy')

        gps_valid, gps_message = verify_gps(
            latitude,
            longitude,
            accuracy
        )

        if not gps_valid:

            return JsonResponse({
                'success': False,
                'message': gps_message
            })

        now = timezone.localtime()

        if now < attendance.lunch_out:

            return JsonResponse({
                'success': False,
                'message': 'Invalid lunch return time.'
            })

        attendance.lunch_in = now

        attendance.save(
            update_fields=['lunch_in', 'updated_at']
        )

    return JsonResponse({
        'success': True,
        'message': 'Lunch return recorded successfully.'
    })
@login_required
def admin_attendance_list(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    search = request.GET.get('search', '').strip()

    selected_date = request.GET.get(
        'date',
        timezone.localdate().isoformat()
    )

    status = request.GET.get('status', '')

    lunch_status = request.GET.get('lunch_status', '')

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

        if valid_date:

            records = records.filter(date=valid_date)

        else:

            records = records.none()

    total_records = records.count()

    present_count = records.filter(
        status='present'
    ).count()

    absent_count = records.filter(
        status='absent'
    ).count()

    leave_count = records.filter(
        status='leave'
    ).count()

    pending_lunch_count = records.filter(
        lunch_out__isnull=False,
        lunch_in__isnull=True
    ).count()

    if status in ['present', 'absent', 'leave']:

        records = records.filter(status=status)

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

    records = records.order_by(
        '-date',
        'student__student_id'
    )

    paginator = Paginator(records, 10)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    context = {

        'page_obj': page_obj,

        'search': search,

        'selected_date': selected_date,

        'selected_status': status,

        'lunch_status': lunch_status,

        'total_records': total_records,

        'present_count': present_count,

        'absent_count': absent_count,

        'leave_count': leave_count,

        'pending_lunch_count': pending_lunch_count

    }

    return render(
        request,
        'attendance/admin_attendance_list.html',
        context
    )
@login_required
def admin_add_attendance(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    if request.method == 'POST':
        form = AttendanceForm(request.POST)

        try:
            with transaction.atomic():
                # Lock the selected student before form validation.
                raw_id = request.POST.get('student', '')
                try:
                    student_id = int(raw_id)
                except (ValueError, TypeError):
                    student_id = None

                student = None
                if student_id is not None and 0 < student_id <= 9223372036854775807:
                    student = Student.objects.select_for_update().filter(
                        pk=student_id, status='active'
                    ).first()

                if form.is_valid():
                    if student is None or form.cleaned_data['student'].pk != student.pk:
                        form.add_error('student', 'Select an active student.')
                    else:
                        attendance = form.save()
                        AttendanceCorrection.objects.create(
                            attendance=attendance,
                            corrected_by=request.user,
                            previous_data={},
                            updated_data=attendance_snapshot(attendance),
                            reason=form.cleaned_data['reason']
                        )
                        messages.success(request, 'Attendance added successfully.')
                        return redirect('admin_attendance_list')

        except IntegrityError:
            form.add_error(None, 'Unable to save attendance. Check whether a record already exists.')

    else:
        form = AttendanceForm()

    return render(

        request,

        'attendance/admin_attendance_form.html',

        {
            'form': form,
            'title': 'Add Attendance'
        }
    )
@login_required
def admin_edit_attendance(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    if request.method == 'POST':

        with transaction.atomic():

            existing = get_object_or_404(Attendance, id=id)
            student = get_object_or_404(
                Student.objects.select_for_update(),
                id=existing.student_id
            )

            attendance = get_object_or_404(

                Attendance.objects.select_for_update(),

                id=id, student=student
            )

            previous_data = attendance_snapshot(attendance)

            form = AttendanceForm(
                request.POST,
                instance=attendance
            )

            if form.is_valid():

                updated_attendance = form.save(commit=False)

                if 'check_in' in form.changed_data:

                    updated_attendance.check_in_latitude = None
                    updated_attendance.check_in_longitude = None

                if 'check_out' in form.changed_data:

                    updated_attendance.check_out_latitude = None
                    updated_attendance.check_out_longitude = None

                updated_data = attendance_snapshot(
                    updated_attendance
                )

                if previous_data != updated_data:

                    updated_attendance.save()

                    AttendanceCorrection.objects.create(

                        attendance=updated_attendance,

                        corrected_by=request.user,

                        previous_data=previous_data,

                        updated_data=updated_data,

                        reason=form.cleaned_data['reason']
                    )

                    messages.success(
                        request,
                        'Attendance updated successfully.'
                    )

                else:

                    messages.info(
                        request,
                        'No attendance changes were made.'
                    )

                return redirect('admin_attendance_list')

    else:

        attendance = get_object_or_404(
            Attendance,
            id=id
        )

        form = AttendanceForm(instance=attendance)

    return render(

        request,

        'attendance/admin_attendance_form.html',

        {
            'form': form,
            'attendance': attendance,
            'title': 'Edit Attendance'
        }
    )
@login_required
def admin_attendance_history(request, id):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    attendance = get_object_or_404(
        Attendance,
        id=id
    )

    corrections = AttendanceCorrection.objects.filter(

        attendance=attendance

    ).select_related(
        'corrected_by'
    ).order_by(
        '-corrected_at'
    )

    return render(

        request,

        'attendance/admin_attendance_history.html',

        {
            'attendance': attendance,
            'corrections': corrections
        }
    )
@login_required
@never_cache
def student_attendance_history(request):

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

    today = timezone.localdate()

    selected_month = request.GET.get(
        'month',
        today.strftime('%Y-%m')
    )

    selected_status = request.GET.get('status', '')

    records = Attendance.objects.filter(
        student=student
    )

    if selected_month:

        try:

            month_date = datetime.strptime(
                selected_month,
                '%Y-%m'
            )

            records = records.filter(
                date__year=month_date.year,
                date__month=month_date.month
            )

        except ValueError:

            records = records.none()

    total_days = records.count()

    present_days = records.filter(
        status='present'
    ).count()

    absent_days = records.filter(
        status='absent'
    ).count()

    leave_days = records.filter(
        status='leave'
    ).count()

    morning_sessions = records.filter(
        status='present',
        morning_session=True
    ).count()

    afternoon_sessions = records.filter(
        status='present',
        afternoon_session=True
    ).count()

    pending_lunch_returns = records.filter(
        lunch_out__isnull=False,
        lunch_in__isnull=True
    ).count()

    if selected_status in [
        'present',
        'absent',
        'leave'
    ]:

        records = records.filter(
            status=selected_status
        )

    records = records.order_by('-date')

    paginator = Paginator(records, 10)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    context = {

        'student': student,

        'page_obj': page_obj,

        'selected_month': selected_month,

        'selected_status': selected_status,

        'total_days': total_days,

        'present_days': present_days,

        'absent_days': absent_days,

        'leave_days': leave_days,

        'morning_sessions': morning_sessions,

        'afternoon_sessions': afternoon_sessions,

        'pending_lunch_returns': pending_lunch_returns,

    }

    return render(

        request,

        'attendance/student_attendance_history.html',

        context
    )
@login_required
def admin_attendance_analytics(request):

    if request.user.role != 'admin':

        return HttpResponseForbidden()

    today = timezone.localdate()

    selected_month = request.GET.get(
        'month',
        today.strftime('%Y-%m')
    )

    search = request.GET.get('search', '').strip()

    try:

        month_date = datetime.strptime(
            selected_month,
            '%Y-%m'
        )

    except ValueError:

        month_date = today

        selected_month = today.strftime('%Y-%m')

    month_filter = Q(
        attendance_records__date__year=month_date.year,
        attendance_records__date__month=month_date.month
    )

    students = Student.objects.select_related(
        'user'
    ).all()

    if search:

        students = students.filter(

            Q(student_id__icontains=search) |

            Q(user__first_name__icontains=search) |

            Q(user__last_name__icontains=search)

        )

    students = students.annotate(

        total_days=Count(
            'attendance_records',
            filter=month_filter
        ),

        present_days=Count(
            'attendance_records',
            filter=month_filter & Q(
                attendance_records__status='present'
            )
        ),

        absent_days=Count(
            'attendance_records',
            filter=month_filter & Q(
                attendance_records__status='absent'
            )
        ),

        leave_days=Count(
            'attendance_records',
            filter=month_filter & Q(
                attendance_records__status='leave'
            )
        ),

        morning_sessions=Count(
            'attendance_records',
            filter=month_filter & Q(
                attendance_records__status='present',
                attendance_records__morning_session=True
            )
        ),

        afternoon_sessions=Count(
            'attendance_records',
            filter=month_filter & Q(
                attendance_records__status='present',
                attendance_records__afternoon_session=True
            )
        ),

        pending_lunch_returns=Count(
            'attendance_records',
            filter=month_filter & Q(
                attendance_records__lunch_out__isnull=False,
                attendance_records__lunch_in__isnull=True
            )
        )

    ).order_by('student_id')

    students = list(students)

    total_students = len(students)

    total_present = 0

    total_absent = 0

    total_leave = 0

    total_recorded_days = 0

    for student in students:

        if student.total_days > 0:

            student.attendance_percentage = round(

                student.present_days /
                student.total_days * 100,

                2
            )

        else:

            student.attendance_percentage = None

        total_present += student.present_days

        total_absent += student.absent_days

        total_leave += student.leave_days

        total_recorded_days += student.total_days

    if total_recorded_days > 0:

        overall_percentage = round(

            total_present /
            total_recorded_days * 100,

            2
        )

    else:

        overall_percentage = None

    context = {

        'students': students,

        'selected_month': selected_month,

        'search': search,

        'total_students': total_students,

        'total_present': total_present,

        'total_absent': total_absent,

        'total_leave': total_leave,

        'total_recorded_days': total_recorded_days,

        'overall_percentage': overall_percentage,

    }

    return render(

        request,

        'attendance/admin_attendance_analytics.html',

        context
    )