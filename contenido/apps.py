"""Configuración de la app ``contenido`` (noticias, parques, ayuda y contacto)."""
from django.apps import AppConfig


class ContenidoConfig(AppConfig):
    """Declara la app del contenido editorial y de las páginas de parques."""

    name = "contenido"
    verbose_name = "Contenido de la comunidad"
