from rest_framework import permissions


class IsStudent(permissions.BasePermission):
    message = 'Only students can use this endpoint.'

    def has_permission(self, request, view):
        profile = getattr(request.user, 'profile', None)
        return bool(request.user.is_authenticated and profile and profile.is_student)
