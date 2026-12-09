"""Configuración de la app ``core`` (acceso, identificador y páginas base)."""
from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Declara el núcleo: usuarios, autenticación, BirdNET y carrusel."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "core"
    verbose_name = "Núcleo de BirdWatch"
