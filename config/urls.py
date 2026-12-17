from django.contrib import admin
from django.urls import include, path, re_path

from eventos.errores import error_servidor, no_encontrado

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('eventos.api_urls')),
    re_path(r'^.*$', no_encontrado),
]


handler404 = 'eventos.errores.no_encontrado'
handler500 = 'eventos.errores.error_servidor'
