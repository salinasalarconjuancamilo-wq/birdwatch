"""Configuración del panel de administración del núcleo.

Expone las detecciones de BirdNET en modo de solo lectura y el control de
intentos fallidos de cada cuenta.
"""
from django.contrib import admin

from .models import ControlAcceso, Deteccion


@admin.register(Deteccion)
class DeteccionAdmin(admin.ModelAdmin):
    """Consulta las identificaciones guardadas; no permite editarlas."""

    list_display = ("especie_es", "especie_en", "confianza", "usuario", "creado_en")
    list_filter = ("usuario",)
    search_fields = ("especie_es", "especie_en", "nombre_cientifico")
    readonly_fields = [campo.name for campo in Deteccion._meta.fields]


@admin.register(ControlAcceso)
class ControlAccesoAdmin(admin.ModelAdmin):
    """Revisa y desbloquea cuentas con intentos fallidos de acceso."""

    list_display = ("usuario", "intentos_fallidos", "bloqueado_hasta")
    search_fields = ("usuario__email", "usuario__username")
    list_filter = ("bloqueado_hasta",)
