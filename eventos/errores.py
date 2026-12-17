"""Vistas de error de Django (fuera de DRF) para que siempre respondan JSON."""
from django.http import JsonResponse


def no_encontrado(request, exception=None, *args, **kwargs):
    return JsonResponse({'detail': 'No encontrado.'}, status=404)


def error_servidor(request, *args, **kwargs):
    return JsonResponse({'detail': 'Error interno del servidor.'}, status=500)
