from courses.models import Course


def get_manageable_courses(user):

    courses = Course.objects.filter(
        status='active'
    )

    if not user.is_authenticated or not user.is_active:

        return courses.none()

    if user.role == 'admin':

        return courses

    if user.role == 'trainer':

        return courses.filter(
            trainer_assignments__trainer__user=user,
            trainer_assignments__trainer__status='active',
            trainer_assignments__is_active=True,
        ).distinct()

    return courses.none()


def get_student_learning_courses(user):

    if (
        not user.is_authenticated
        or not user.is_active
        or user.role != 'student'
    ):

        return Course.objects.none()

    return Course.objects.filter(
        enrollments__student__user=user,
        enrollments__student__status='active',
        enrollments__status__in=[
            'active',
            'completed',
        ],
        status='active',
    ).distinct()