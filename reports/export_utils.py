import csv
import logging

from PIL import Image as PILImage
from institute_settings.models import InstituteSettings

from io import BytesIO
from xml.sax.saxutils import escape

from django.http import HttpResponse
from django.utils import timezone
from .utils import (
    get_student_performance_reports,
    get_attendance_leave_reports,
    get_financial_reports,
    get_course_performance_reports,
    get_trainer_performance_reports,
    get_consolidated_student_report,
)
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    LongTable,
    TableStyle,
    Image,
)


def safe_csv_value(value):

    if value is None:
        return ''

    if isinstance(value, str):

        if value.lstrip().startswith(
            ('=', '+', '-', '@', '\t', '\r', '\n')
        ):

            return "'" + value

    return value


def export_csv(filename, headers, rows):

    response = HttpResponse(
        content_type='text/csv; charset=utf-8'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="{filename}.csv"'
    )

    response['Cache-Control'] = 'no-store, private'

    response.write('\ufeff')

    writer = csv.writer(response)

    writer.writerow([safe_csv_value(value) for value in headers])

    for row in rows:

        writer.writerow([
            safe_csv_value(value)
            for value in row
        ])

    return response


logger = logging.getLogger(__name__)


def report_text(value):
    return escape(str(value or '')).replace('\n', '<br/>')


def export_pdf(filename, title, sections):

    config = InstituteSettings.get_settings()
    primary = colors.HexColor(config.primary_color)
    secondary = colors.HexColor(config.secondary_color)
    # Choose readable foreground even for a light custom color.
    luminance = sum(v * w for v, w in zip(
        (secondary.red, secondary.green, secondary.blue),
        (0.299, 0.587, 0.114)
    ))
    header_foreground = colors.black if luminance > 0.55 else colors.white

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=30,
        bottomMargin=30,
        author=config.institute_name,
        title=title
    )

    styles = getSampleStyleSheet()

    cell_style = ParagraphStyle(
        name='ReportCell',
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        wordWrap='CJK'
    )

    header_style = ParagraphStyle(
        name='ReportHeader',
        parent=cell_style,
        fontName='Helvetica-Bold',
        textColor=header_foreground
    )

    elements = []

    styles['Title'].textColor = secondary
    styles['Heading1'].textColor = secondary
    styles['Heading2'].textColor = secondary

    if config.logo:
        try:
            with config.logo.open('rb') as source:
                with PILImage.open(source) as image:
                    image.thumbnail((600, 600))
                    logo_buffer = BytesIO()
                    image.convert('RGBA').save(logo_buffer, format='PNG')
                    logo_buffer.seek(0)
            logo = Image(logo_buffer)
            scale = min(100 / logo.imageWidth, 65 / logo.imageHeight)
            logo.drawWidth = logo.imageWidth * scale
            logo.drawHeight = logo.imageHeight * scale
            logo.hAlign = 'CENTER'
            elements.append(logo)
        except (OSError, ValueError):
            logger.warning('Unable to load institute report logo', exc_info=True)

    elements.append(Paragraph(report_text(config.institute_name), styles['Title']))
    contact_style = ParagraphStyle(
        'InstituteContact', parent=styles['Normal'], alignment=1,
        fontSize=9, leading=12
    )
    if config.address:
        elements.append(Paragraph(report_text(config.address), contact_style))
    contact = ' | '.join(filter(None, [config.phone, config.email, config.website]))
    if contact:
        elements.append(Paragraph(report_text(contact), contact_style))
    if config.report_header:
        elements.append(Spacer(1, 6))
        elements.append(Paragraph(report_text(config.report_header), contact_style))

    elements.append(
        Paragraph(escape(title), styles['Heading1'])
    )

    elements.append(
        Paragraph(
            f"Generated: {timezone.localtime():%d-%m-%Y %I:%M %p}",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 15))

    for section in sections:

        elements.append(
            Paragraph(
                escape(section['title']),
                styles['Heading2']
            )
        )

        headers = section['headers']

        rows = section['rows']

        table_data = [[
            Paragraph(
                escape(str(header)),
                header_style
            )
            for header in headers
        ]]

        for row in rows:

            table_data.append([

                Paragraph(
                    escape(
                        str(value)
                        if value is not None else '-'
                    ).replace('\n', '<br/>'),
                    cell_style
                )

                for value in row

            ])

        if not rows:

            table_data.append([
                Paragraph(
                    'No records available.',
                    cell_style
                )
            ] + [''] * (len(headers) - 1))

        table = LongTable(
            table_data,
            colWidths=[
                document.width / len(headers)
            ] * len(headers),
            repeatRows=1,
            splitByRow=1,
            splitInRow=1
        )

        table.setStyle(TableStyle([

            (
                'BACKGROUND',
                (0, 0),
                (-1, 0),
                secondary
            ),

            (
                'ROWBACKGROUNDS',
                (0, 1),
                (-1, -1),
                [colors.white, colors.HexColor('#f1f5f9')]
            ),

            (
                'GRID',
                (0, 0),
                (-1, -1),
                0.4,
                colors.lightgrey
            ),

            (
                'VALIGN',
                (0, 0),
                (-1, -1),
                'TOP'
            ),

            (
                'TOPPADDING',
                (0, 0),
                (-1, -1),
                7
            ),

            (
                'BOTTOMPADDING',
                (0, 0),
                (-1, -1),
                7
            ),

        ]))

        elements.append(table)

        elements.append(Spacer(1, 18))

    if config.report_footer:
        elements.append(Paragraph(report_text(config.report_footer), styles['Normal']))

    def add_page_number(canvas, doc):

        canvas.saveState()

        canvas.setStrokeColor(primary)
        canvas.line(25, 25, landscape(A4)[0] - 25, 25)
        canvas.setFont('Helvetica', 9)

        canvas.drawRightString(
            landscape(A4)[0] - 25,
            15,
            f'Page {doc.page}'
        )

        canvas.restoreState()

    document.build(
        elements,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="{filename}.pdf"'
    )

    response['Cache-Control'] = 'no-store, private'

    buffer.close()

    return response
def student_performance_export_data(
    search='',
    course_id='',
    status='',
    progress_level=''
):

    reports = get_student_performance_reports(
        search=search,
        course_id=course_id,
        status=status
    )

    if progress_level in [
        'Excellent',
        'Good',
        'Average',
        'Needs Improvement',
        'No Activity'
    ]:

        reports = [
            report for report in reports
            if report['progress_level'] == progress_level
        ]

    headers = [
        'Student ID',
        'Student Name',
        'Course',
        'Enrollment Status',
        'Topic Progress (%)',
        'Task Progress (%)',
        'Presentation Progress (%)',
        'Overall Progress (%)',
        'Progress Level'
    ]

    rows = []

    for report in reports:

        student = report['student']

        rows.append([
            student.student_id,
            student.user.get_full_name()
            or student.user.username,
            report['course'].course_name,
            report['enrollment'].get_status_display(),
            report['topic_percentage'],
            report['task_percentage'],
            report['presentation_percentage'],
            report['overall_progress'],
            report['progress_level'],
        ])

    return headers, rows
def attendance_leave_export_data(
    year,
    month,
    search='',
    course_id=''
):

    reports = get_attendance_leave_reports(
        year=year,
        month=month,
        search=search,
        course_id=course_id
    )

    headers = [
        'Student ID',
        'Student Name',
        'Recorded Days',
        'Present',
        'Absent',
        'Recorded Leave',
        'Approved Leave Days',
        'Pending Applications',
        'Morning Sessions',
        'Afternoon Sessions',
        'Attendance (%)'
    ]

    rows = []

    for report in reports:

        student = report['student']

        rows.append([
            student.student_id,
            student.user.get_full_name()
            or student.user.username,
            report['total_recorded_days'],
            report['present_days'],
            report['absent_days'],
            report['recorded_leave_days'],
            report['approved_leave_days'],
            report['pending_leaves'],
            report['morning_sessions'],
            report['afternoon_sessions'],
            (
                report['attendance_percentage']
                if report['total_recorded_days']
                else 'N/A'
            ),
        ])

    return headers, rows
def financial_export_data(
    year,
    month=0,
    search='',
    course_id='',
    payment_status=''
):

    data = get_financial_reports(
        year=year,
        month=month,
        search=search,
        course_id=course_id
    )

    reports = data['reports']

    if payment_status in [
        'Fully Paid',
        'Partially Paid',
        'Unpaid'
    ]:

        reports = [
            report for report in reports
            if report['payment_status'] == payment_status
        ]

    headers = [
        'Student ID',
        'Student Name',
        'Course',
        'Original Fee (INR)',
        'Discount (INR)',
        'Payable (INR)',
        'Collected (INR)',
        'Outstanding (INR)',
        'Payment Status'
    ]

    rows = []

    for report in reports:

        student = report['student']

        rows.append([
            student.student_id,
            student.user.get_full_name()
            or student.user.username,
            report['course'].course_name,
            report['original_fee'],
            report['discount'],
            report['payable'],
            report['collected'],
            report['outstanding'],
            report['payment_status'],
        ])

    return headers, rows
def course_performance_export_data(
    search='',
    status=''
):

    reports = get_course_performance_reports(
        search=search,
        status=status
    )

    headers = [
        'Course Code',
        'Course Name',
        'Status',
        'Active Trainers',
        'Enrollments',
        'Active',
        'Completed',
        'Discontinued',
        'Topic Progress (%)',
        'Task Completion (%)',
        'Presentation Completion (%)',
        'Course Completion (%)'
    ]

    rows = []

    for report in reports:

        course = report['course']

        rows.append([
            course.course_code,
            course.course_name,
            course.get_status_display(),
            report['active_trainers'],
            report['total_enrollments'],
            report['active_enrollments'],
            report['completed_enrollments'],
            report['discontinued_enrollments'],
            (
                report['topic_progress']
                if report['total_expected_topics']
                else 'N/A'
            ),
            (
                report['task_completion']
                if report['total_tasks']
                else 'N/A'
            ),
            (
                report['presentation_completion']
                if report['total_presentations']
                else 'N/A'
            ),
            (
                report['course_completion']
                if report['total_enrollments']
                else 'N/A'
            ),
        ])

    return headers, rows
def trainer_performance_export_data(
    search='',
    status=''
):

    reports = get_trainer_performance_reports(
        search=search,
        status=status
    )

    headers = [
        'Trainer ID',
        'Trainer Name',
        'Specialization',
        'Status',
        'Assigned Courses',
        'Assigned Students',
        'Tasks Assigned',
        'Tasks Completed',
        'Pending Reviews',
        'Total Reviews',
        'Presentations Assigned',
        'Presentations Evaluated',
        'Topic Records Updated'
    ]

    rows = []

    for report in reports:

        trainer = report['trainer']

        rows.append([
            trainer.trainer_id,
            trainer.user.get_full_name()
            or trainer.user.username,
            trainer.specialization,
            trainer.get_status_display(),
            report['assigned_courses'],
            report['assigned_students'],
            report['total_tasks_assigned'],
            report['completed_tasks'],
            report['pending_reviews'],
            report['total_reviews'],
            report['total_presentations_assigned'],
            report['total_evaluations'],
            report['topic_updates'],
        ])

    return headers, rows
def consolidated_student_export_data(student):

    data = get_consolidated_student_report(student)

    sections = [

        {
            'title': 'Student Information',

            'headers': ['Field', 'Details'],

            'rows': [
                ['Student ID', student.student_id],
                [
                    'Name',
                    student.user.get_full_name()
                    or student.user.username
                ],
                ['Email', student.user.email],
                ['Phone', student.phone],
                ['Date of Birth', student.date_of_birth],
                ['Gender', student.get_gender_display()],
                ['Qualification', student.qualification],
                ['Address', student.address],
                ['Joining Date', student.joining_date],
                ['Status', student.get_status_display()],
            ],
        },

        {
            'title': 'Course Enrollments',

            'headers': [
                'Course',
                'Enrollment Date',
                'Status'
            ],

            'rows': [
                [
                    enrollment.course.course_name,
                    enrollment.enrollment_date,
                    enrollment.get_status_display(),
                ]
                for enrollment in data['enrollments']
            ],
        },

        {
            'title': 'Attendance Summary',

            'headers': ['Metric', 'Value'],

            'rows': [
                ['Recorded Days', data['total_attendance']],
                ['Present Days', data['present_days']],
                ['Absent Days', data['absent_days']],
                ['Recorded Leave Days', data['leave_days']],
                ['Morning Sessions', data['morning_sessions']],
                ['Afternoon Sessions', data['afternoon_sessions']],
                [
                    'Attendance Percentage',
                    (
                        f"{data['attendance_percentage']}%"
                        if data['total_attendance']
                        else 'N/A'
                    )
                ],
            ],
        },

        {
            'title': 'Recent Attendance - Last 10 Records',

            'headers': [
                'Date',
                'Check In',
                'Lunch Out',
                'Lunch Return',
                'Check Out',
                'Status'
            ],

            'rows': [
                [
                    record.date,

                    timezone.localtime(
                        record.check_in
                    ).strftime('%I:%M %p')
                    if record.check_in else '-',

                    timezone.localtime(
                        record.lunch_out
                    ).strftime('%I:%M %p')
                    if record.lunch_out else '-',

                    timezone.localtime(
                        record.lunch_in
                    ).strftime('%I:%M %p')
                    if record.lunch_in else '-',

                    timezone.localtime(
                        record.check_out
                    ).strftime('%I:%M %p')
                    if record.check_out else '-',

                    record.get_status_display(),
                ]
                for record in data['recent_attendance']
            ],
        },

        {
            'title': 'Leave History',

            'headers': [
                'Leave Type',
                'Start Date',
                'End Date',
                'Total Days',
                'Status'
            ],

            'rows': [
                [
                    leave.get_leave_type_display(),
                    leave.start_date,
                    leave.end_date,
                    leave.total_days,
                    leave.get_status_display(),
                ]
                for leave in data['leaves']
            ],
        },

        {
            'title': 'Financial Summary',

            'headers': ['Metric', 'Amount (INR)'],

            'rows': [
                ['Original Fees', data['total_original_fee']],
                ['Discount', data['total_discount']],
                ['Payable', data['total_payable']],
                ['Collected', data['total_collected']],
                ['Outstanding', data['total_outstanding']],
            ],
        },

        {
            'title': 'Course-wise Fee Details',

            'headers': [
                'Course',
                'Payable (INR)',
                'Collected (INR)',
                'Outstanding (INR)'
            ],

            'rows': [
                [
                    report['course'].course_name,
                    report['payable'],
                    report['collected'],
                    report['outstanding'],
                ]
                for report in data['fee_reports']
            ],
        },

        {
            'title': 'Payment History',

            'headers': [
                'Receipt Number',
                'Course',
                'Payment Date',
                'Amount (INR)',
                'Status'
            ],

            'rows': [
                [
                    payment.receipt_number,
                    payment.fee_account.enrollment.course.course_name,
                    payment.payment_date,
                    payment.amount,
                    payment.get_status_display(),
                ]
                for payment in data['payments']
            ],
        },

        {
            'title': 'Course Learning Progress',

            'headers': [
                'Course',
                'Total Topics',
                'Completed Topics',
                'Progress (%)'
            ],

            'rows': [
                [
                    report['course'].course_name,
                    report['total_topics'],
                    report['completed_topics'],
                    (
                        report['progress_percentage']
                        if report['total_topics']
                        else 'N/A'
                    ),
                ]
                for report in data['learning_reports']
            ],
        },

        {
            'title': 'Topic-wise Learning Progress',

            'headers': [
                'Course',
                'Topic',
                'Status',
                'Trainer Remarks'
            ],

            'rows': [
                [
                    report['course'].course_name,
                    item['topic'].topic_name,
                    item['status'],
                    item['remarks'],
                ]
                for report in data['learning_reports']
                for item in report['topic_details']
            ],
        },

        {
            'title': 'Practical Task Performance',

            'headers': [
                'Course',
                'Topic',
                'Task',
                'Due Date',
                'Status'
            ],

            'rows': [
                [
                    task.enrollment.course.course_name,
                    task.topic.topic_name,
                    task.title,
                    task.due_date,
                    task.get_status_display(),
                ]
                for task in data['tasks']
            ],
        },

        {
            'title': 'Presentation Performance',

            'headers': [
                'Course',
                'Presentation',
                'Scheduled Date',
                'Status',
                'Score',
                'Trainer Feedback'
            ],

            'rows': [
                [
                    presentation.enrollment.course.course_name,
                    presentation.title,
                    presentation.scheduled_date,
                    presentation.get_status_display(),
                    (
                        presentation.score
                        if presentation.score is not None
                        else 'Not Evaluated'
                    ),
                    presentation.trainer_feedback,
                ]
                for presentation in data['presentations']
            ],
        },

        {
            'title': 'Learning Performance Summary',

            'headers': ['Metric', 'Value'],

            'rows': [
                ['Total Tasks', data['total_tasks']],
                ['Completed Tasks', data['completed_tasks']],
                ['Average Task Score', data['average_task_score']],
                ['Total Presentations', data['total_presentations']],
                ['Completed Presentations', data['completed_presentations']],
                [
                    'Average Presentation Score',
                    data['average_presentation_score']
                ],
            ],
        },

    ]

    return sections