import csv

from django.http import HttpResponse
from django.utils import timezone
from django.db.models import Q
from django.views.decorators.cache import never_cache

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from courses.models import Course
from learning.models import ProgressAuditLog
from learning.utils import get_learning_analytics

from .permissions import IsAdmin

from .learning_serializers import (
    LearningCourseSerializer,
    ProgressAuditLogSerializer,
)


def get_filters(request):

    course = request.query_params.get("course", "").strip()
    search = request.query_params.get("search", "").strip()[:200]

    if course:

        if (
            not course.isascii()
            or not course.isdigit()
            or len(course) > 18
            or int(course) <= 0
        ):
            return None

        course = int(course)

    else:

        course = None

    return {
        "course": course,
        "search": search,
    }


def prepare_analytics(user, filters):

    analytics = get_learning_analytics(
        user,
        course_id=filters["course"],
        search=filters["search"],
    )

    student_report = []

    for row in analytics["student_report"]:

        item = dict(row)

        enrollment = item.pop("enrollment")

        item["enrollment_id"] = enrollment.id

        student_report.append(item)

    analytics["student_report"] = student_report

    return analytics


@never_cache
@api_view(["GET"])
@permission_classes([IsAdmin])
def learning_analytics_api(request):

    filters = get_filters(request)

    if filters is None:

        return Response(
            {"message": "Invalid course filter."},
            status=400,
        )

    analytics = prepare_analytics(
        request.user,
        filters,
    )

    courses = Course.objects.all().order_by(
        "course_name"
    )

    return Response({

        "analytics": analytics,

        "courses": LearningCourseSerializer(
            courses,
            many=True,
        ).data,

        "filters": filters,

        "today": timezone.localdate(),

    })


def safe_csv_text(value):

    if value is None:
        return ""

    if isinstance(value, str):

        if value.lstrip().startswith(
            ("=", "+", "-", "@")
        ) or value.startswith(("\t", "\r", "\n")):

            return "'" + value

    return value


@never_cache
@api_view(["GET"])
@permission_classes([IsAdmin])
def export_learning_analytics_api(request):

    filters = get_filters(request)

    if filters is None:

        return Response(
            {"message": "Invalid course filter."},
            status=400,
        )

    analytics = prepare_analytics(
        request.user,
        filters,
    )

    today = timezone.localdate()

    response = HttpResponse(
        content_type="text/csv; charset=utf-8"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="learning_report_{today}.csv"'
    )

    response.write("\ufeff")

    writer = csv.writer(response)

    def write_row(values):

        writer.writerow([
            safe_csv_text(value)
            for value in values
        ])

    write_row(["Learning Analytics Report"])
    write_row(["Generated Date", str(today)])
    write_row(["Search", filters["search"]])
    write_row(["Course ID", filters["course"] or "All"])
    write_row([])

    write_row(["Overall Summary"])

    for label, key in [

        ("Total Students", "total_students"),
        ("Total Enrollments", "total_enrollments"),
        ("Total Courses", "total_courses"),
        ("Total Topics", "total_topics"),
        ("Completed Topics", "completed_topics"),
        ("Overall Progress (%)", "overall_progress"),

    ]:

        write_row([label, analytics[key]])

    write_row([])
    write_row(["Student Performance Report"])

    write_row([

        "Student ID",
        "Student Name",
        "Course",
        "Total Topics",
        "Completed Topics",
        "Progress (%)",
        "Total Tasks",
        "Completed Tasks",
        "Total Presentations",
        "Completed Presentations",
        "Average Task Score / 10",
        "Average Presentation Score / 10",

    ])

    for row in analytics["student_report"]:

        write_row([

            row["student_id"],
            row["student_name"],
            row["course_name"],
            row["total_topics"],
            row["completed_topics"],
            row["progress_percentage"],
            row["total_tasks"],
            row["completed_tasks"],
            row["total_presentations"],
            row["completed_presentations"],
            row["task_average"],
            row["presentation_average"],

        ])

    write_row([])
    write_row(["Course Performance Report"])

    write_row([

        "Course",
        "Students",
        "Total Topics",
        "Completed Topics",
        "Progress (%)",
        "Total Tasks",
        "Completed Tasks",
        "Total Presentations",
        "Completed Presentations",

    ])

    for row in analytics["course_report"]:

        write_row([

            row["course_name"],
            row["students"],
            row["total_topics"],
            row["completed_topics"],
            row["progress_percentage"],
            row["total_tasks"],
            row["completed_tasks"],
            row["total_presentations"],
            row["completed_presentations"],

        ])

    return response


@never_cache
@api_view(["GET"])
@permission_classes([IsAdmin])
def learning_audit_history_api(request):

    search = request.query_params.get(
        "search", ""
    ).strip()[:200]

    module = request.query_params.get(
        "module", ""
    ).strip()

    action = request.query_params.get(
        "action", ""
    ).strip()[:50]

    logs = ProgressAuditLog.objects.select_related(

        "performed_by",
        "enrollment__student__user",
        "enrollment__course",

    ).order_by("-created_at", "-id")

    actions = list(

        logs.order_by("action")
        .values_list("action", flat=True)
        .distinct()

    )

    modules = [

        {"value": value, "label": label}

        for value, label in
        ProgressAuditLog._meta.get_field("module").choices

    ]

    if module:

        logs = logs.filter(module=module)

    if action:

        logs = logs.filter(action=action)

    if search:

        logs = logs.filter(

            Q(action__icontains=search)
            | Q(remarks__icontains=search)
            | Q(performed_by__username__icontains=search)
            | Q(performed_by__first_name__icontains=search)
            | Q(performed_by__last_name__icontains=search)
            | Q(enrollment__student__student_id__icontains=search)
            | Q(enrollment__student__user__first_name__icontains=search)
            | Q(enrollment__student__user__last_name__icontains=search)

        )

    paginator = PageNumberPagination()

    paginator.page_size = 10

    page = paginator.paginate_queryset(
        logs,
        request,
    )

    return Response({

        "count": paginator.page.paginator.count,

        "next": paginator.get_next_link(),

        "previous": paginator.get_previous_link(),

        "results": ProgressAuditLogSerializer(
            page,
            many=True,
        ).data,

        "modules": modules,

        "actions": actions,

    })