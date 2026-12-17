from rest_framework.pagination import PageNumberPagination


class PaginacionEventos(PageNumberPagination):
    """6 por página, el cliente puede pedir ?page_size=N (máximo 50).

    La respuesta tiene el sobre estándar: count, next, previous, results.
    Una página inexistente lanza NotFound -> 404 en JSON.
    """

    page_size = 6
    page_size_query_param = 'page_size'
    max_page_size = 50
