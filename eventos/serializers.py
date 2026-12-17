from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Categoria, Etiqueta, Evento



class UsuarioSerializer(serializers.ModelSerializer):
    """Solo id, username y email: nunca la contraseña."""

    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class RegistroSerializer(serializers.ModelSerializer):
    """A1: password y password2 son write_only, así nunca vuelven en la respuesta."""

    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'password2']
        extra_kwargs = {'email': {'required': False, 'allow_blank': True}}

    def validate(self, attrs):
        errores = {}
        if attrs['password'] != attrs['password2']:
            errores['password2'] = ['Las contraseñas no coinciden.']
        try:
            usuario = User(username=attrs.get('username', ''), email=attrs.get('email', ''))
            validate_password(attrs['password'], user=usuario)
        except DjangoValidationError as e:
            errores['password'] = list(e.messages)
        if errores:
            raise serializers.ValidationError(errores)
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        return User.objects.create_user(**validated_data)



class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre']  



class EtiquetaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Etiqueta
        fields = ['id', 'nombre']  



class EventoSerializer(serializers.ModelSerializer):
    titulo = serializers.CharField(min_length=3, max_length=200)
    descripcion = serializers.CharField(min_length=10)
    lugar = serializers.CharField(min_length=1, max_length=150)
    categoria = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.all(), required=False, allow_null=True
    )
    etiquetas = serializers.PrimaryKeyRelatedField(
        queryset=Etiqueta.objects.all(), many=True, required=False
    )


    categoria_detalle = CategoriaSerializer(source='categoria', read_only=True)
    etiquetas_detalle = EtiquetaSerializer(source='etiquetas', many=True, read_only=True)
    organizador = serializers.ReadOnlyField(source='organizador.username')

    class Meta:
        model = Evento
        fields = [
            'id', 'titulo', 'descripcion', 'lugar',
            'categoria', 'categoria_detalle',
            'etiquetas', 'etiquetas_detalle',
            'organizador',
        ]

    def create(self, validated_data):
        etiquetas = validated_data.pop('etiquetas', [])
        evento = Evento.objects.create(**validated_data)  
        evento.etiquetas.set(etiquetas)
        return evento

    def update(self, instance, validated_data):
        etiquetas = validated_data.pop('etiquetas', None)
        if not self.partial:
            validated_data.setdefault('categoria', None)
            if etiquetas is None:
                etiquetas = []
        for campo, valor in validated_data.items():
            setattr(instance, campo, valor)
        instance.save()
        if etiquetas is not None:
            instance.etiquetas.set(etiquetas)  
        return instance
