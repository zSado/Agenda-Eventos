from django.db.models.functions import Lower
from rest_framework import filters, generics, mixins, permissions, status, viewsets
from rest_framework.response import Response

from .models import Categoria, Etiqueta, Evento
from .pagination import PaginacionEventos
from .permissions import EsOrganizadorOSoloLectura
from .serializers import (
    CategoriaSerializer,
    EtiquetaSerializer,
    EventoSerializer,
    RegistroSerializer,
    UsuarioSerializer,
)



class RegistroView(generics.CreateAPIView):
    """A1 · POST /auth/register/ (público: 201 o 400)."""

    serializer_class = RegistroSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []  


class PerfilView(generics.RetrieveAPIView):
    """A4 · GET /auth/profile/ (sin id en la ruta: siempre el dueño del token)."""

    serializer_class = UsuarioSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user



class CategoriaViewSet(viewsets.ModelViewSet):
    serializer_class = CategoriaSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    pagination_class = None  

    def get_queryset(self):
        return Categoria.objects.order_by(Lower('nombre'), 'id')

    def destroy(self, request, *args, **kwargs):
        categoria = self.get_object()  
        if categoria.eventos.exists():
            return Response(
                {'detail': 'No se puede eliminar: la categoría tiene eventos asociados.'},
                status=status.HTTP_409_CONFLICT,
            )
        return super().destroy(request, *args, **kwargs)  



class EtiquetaViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    """Solo listar y crear: no existen rutas para ver, editar ni eliminar una etiqueta."""

    serializer_class = EtiquetaSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    pagination_class = None

    def get_queryset(self):
        return Etiqueta.objects.order_by(Lower('nombre'), 'id')



class EventoViewSet(viewsets.ModelViewSet):
    serializer_class = EventoSerializer
    pagination_class = PaginacionEventos
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, EsOrganizadorOSoloLectura]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['titulo', 'descripcion', 'lugar']  
    ordering_fields = ['titulo', 'id']
    ordering = ['titulo', 'id']  

    def get_queryset(self):
        queryset = Evento.objects.select_related('categoria', 'organizador').prefetch_related('etiquetas')

       
        if self.action == 'list':
            params = self.request.query_params

            categoria = params.get('categoria')
            if categoria and categoria.isdecimal():  
                valor = int(categoria)
                if valor > 2_147_483_647:
                    queryset = queryset.none()
                else:
                    queryset = queryset.filter(categoria_id=valor)

            if params.get('mios') == '1' and self.request.user.is_authenticated:
                queryset = queryset.filter(organizador=self.request.user)

        return queryset

    def perform_create(self, serializer):
        serializer.save(organizador=self.request.user)
