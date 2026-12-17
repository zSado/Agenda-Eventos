from rest_framework import permissions


class EsOrganizadorOSoloLectura(permissions.BasePermission):
    """Leer es libre; modificar o eliminar solo lo puede hacer el organizador del evento.

    Se evalúa DESPUÉS de get_object(): por eso el orden es 401 -> 404 -> 403 -> 400.
    """

    message = 'Solo el organizador del evento puede modificarlo o eliminarlo.'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.organizador_id == request.user.id
