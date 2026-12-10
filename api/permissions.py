from rest_framework import permissions


class IsOwnerOrAdmin(permissions.BasePermission):
    """Allow access to the object's owner, or to city administrators/staff."""

    owner_field = 'resident'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.is_staff or getattr(request.user.profile, 'is_city_admin', False):
            return True
        owner = getattr(obj, self.owner_field, None) or getattr(obj, 'reporter', None) or getattr(obj, 'user', None)
        return owner == request.user


class ReadOnlyOrAdmin(permissions.BasePermission):
    """Public/read-only for everyone; write access restricted to staff/admin."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and (
            request.user.is_staff or getattr(getattr(request.user, 'profile', None), 'is_city_admin', False)
        ))
