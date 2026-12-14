from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):

    message = 'Only administrators can access this resource.'

    def has_permission(self, request, view):

        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and request.user.role == 'admin'
        )


class IsTrainer(BasePermission):

    message = 'Only trainers can access this resource.'

    def has_permission(self, request, view):

        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and request.user.role == 'trainer'
        )


class IsStudent(BasePermission):

    message = 'Only students can access this resource.'

    def has_permission(self, request, view):

        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and request.user.role == 'student'
        )


class IsAdminOrTrainer(BasePermission):

    message = 'Only administrators and trainers can access this resource.'

    def has_permission(self, request, view):

        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and request.user.role in ['admin', 'trainer']
        )