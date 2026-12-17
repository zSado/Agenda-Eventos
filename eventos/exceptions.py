"""
Manejador de excepciones: deja todos los errores con el formato del contrato.

- 401, 403, 404, 405, 409...: solo la clave "detail" (texto).
- 400 de validación: una clave por campo con su lista de mensajes.
- 400 general (JSON mal formado, errores sin campo): clave "detail".
"""
from rest_framework.views import exception_handler


def manejador_excepciones(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    datos = response.data
    if isinstance(datos, list):
        response.data = {'detail': ' '.join(str(m) for m in datos)}
    elif isinstance(datos, dict):
        if 'detail' in datos:
            response.data = {'detail': str(datos['detail'])}
        elif 'non_field_errors' in datos:
            nuevo = {k: v for k, v in datos.items() if k != 'non_field_errors'}
            nuevo['detail'] = ' '.join(str(m) for m in datos['non_field_errors'])
            response.data = nuevo
    return response
