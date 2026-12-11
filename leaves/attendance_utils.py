from django.db import transaction
from django.utils import timezone

from attendance.models import Attendance, AttendanceCorrection
from attendance.utils import attendance_snapshot

from .models import LeaveApplication


# Check whether a student has approved leave
def get_approved_leave(student, date=None):

    if date is None:
        date = timezone.localdate()

    return LeaveApplication.objects.filter(
        student=student,
        status='approved',
        start_date__lte=date,
        end_date__gte=date
    ).first()


# Check approved leave availability
def has_approved_leave(student, date=None):

    return get_approved_leave(
        student,
        date
    ) is not None


# Synchronize existing absent attendance
@transaction.atomic
def sync_approved_leave_attendance(leave, user):

    if leave.status != 'approved':
        return 0

    attendance_records = Attendance.objects.select_for_update().filter(

        student=leave.student,

        date__range=(
            leave.start_date,
            leave.end_date
        ),

        date__lte=timezone.localdate(),

        status='absent',

        check_in__isnull=True,

        check_out__isnull=True,

        lunch_out__isnull=True,

        lunch_in__isnull=True,

        morning_session=False,

        afternoon_session=False

    )

    updated_count = 0

    for attendance in attendance_records:

        previous_data = attendance_snapshot(
            attendance
        )

        attendance.status = 'leave'

        leave_remark = (
            f'Approved leave application LV-{leave.id}'
        )

        attendance.remarks = (
            f'{attendance.remarks}\n{leave_remark}'
            if attendance.remarks
            else leave_remark
        )

        attendance.save(
            update_fields=[
                'status',
                'remarks',
                'updated_at'
            ]
        )

        AttendanceCorrection.objects.create(

            attendance=attendance,

            corrected_by=user,

            previous_data=previous_data,

            updated_data=attendance_snapshot(
                attendance
            ),

            reason=(
                f'Attendance updated automatically '
                f'after approval of leave LV-{leave.id}'
            )

        )

        updated_count += 1

    return updated_count
@transaction.atomic
def reverse_leave_attendance(leave, user):

    if leave.status != 'cancelled':
        return 0

    records = Attendance.objects.select_for_update().filter(
        student=leave.student,
        date__range=(
            leave.start_date,
            leave.end_date
        ),
        date__gte=timezone.localdate(),
        status='leave'
    )

    reversed_count = 0

    for attendance in records:

        latest_correction = (
            AttendanceCorrection.objects.filter(
                attendance=attendance
            ).order_by(
                '-corrected_at',
                '-id'
            ).first()
        )

        if not latest_correction:
            continue

        expected_reason = (
            f'Attendance updated automatically '
            f'after approval of leave LV-{leave.id}'
        )

        if latest_correction.reason != expected_reason:
            continue

        current_data = attendance_snapshot(attendance)

        if current_data != latest_correction.updated_data:
            continue

        original_data = latest_correction.previous_data

        if original_data.get('status') != 'absent':
            continue

        attendance.status = 'absent'

        attendance.remarks = original_data.get(
            'remarks',
            ''
        )

        attendance.save(
            update_fields=[
                'status',
                'remarks',
                'updated_at'
            ]
        )

        AttendanceCorrection.objects.create(

            attendance=attendance,

            corrected_by=user,

            previous_data=current_data,

            updated_data=attendance_snapshot(
                attendance
            ),

            reason=(
                f'Attendance restored after cancellation '
                f'of leave LV-{leave.id}'
            )

        )

        reversed_count += 1

    return reversed_count