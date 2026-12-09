"""Configuración del panel de administración de la app ``aves``.

Registra el catálogo de aves, los avistamientos de la comunidad, sus
comentarios y las validaciones. El panel permite aprobar contenido y editar
el orden o la visibilidad de las aves del carrusel.
"""
from django.contrib import admin

from .models import Ave, Avistamiento, Comentario, Validacion


@admin.register(Ave)
class AveAdmin(admin.ModelAdmin):
    """Administra el catálogo de aves que alimenta el carrusel de la portada."""

    list_display = ("orden", "nombre_comun", "nombre_cientifico", "familia", "zona", "activo")
    list_display_links = ("nombre_comun",)
    list_editable = ("orden", "activo")
    list_filter = ("activo", "familia", "zona")
    search_fields = ("nombre_comun", "nombre_cientifico")


@admin.register(Avistamiento)
class AvistamientoAdmin(admin.ModelAdmin):
    """Administra los avistamientos y permite aprobarlos o marcarlos especiales."""

    list_display = (
        "ave",
        "fecha",
        "lugar",
        "zona",
        "cantidad",
        "usuario",
        "aprobado",
        "caso_especial",
    )
    list_editable = ("aprobado", "caso_especial")
    list_filter = ("aprobado", "caso_especial", "zona", "fecha")
    search_fields = ("ave__nombre_comun", "lugar", "notas")
    date_hierarchy = "fecha"
    readonly_fields = ("creado_en",)


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    """Consultas y moderación de los comentarios de la comunidad."""

    list_display = ("usuario", "avistamiento", "creado_en")
    search_fields = ("texto", "usuario__username")


@admin.register(Validacion)
class ValidacionAdmin(admin.ModelAdmin):
    """Votos de confianza emitidos por los usuarios sobre cada avistamiento."""

    list_display = ("usuario", "avistamiento", "creado_en")
