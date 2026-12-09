"""Pruebas de regresión del listado de avistamientos y sus filtros."""
from datetime import date

from django.test import TestCase

from .models import Ave, Avistamiento


class FiltrosAvistamientosTests(TestCase):
    """Comprueba que los filtros de la URL nunca provoquen un error 500."""

    def setUp(self):
        """Crea un ave y un avistamiento aprobado para las consultas."""
        self.ave = Ave.objects.create(
            nombre_comun="Copetón de prueba",
            nombre_cientifico="Zonotrichia capensis",
        )
        Avistamiento.objects.create(
            ave=self.ave,
            fecha=date(2026, 1, 1),
            lugar="Sendero de prueba",
            zona="Bosque altoandino",
            aprobado=True,
        )

    def test_especie_no_numerica_se_ignora_sin_error(self):
        """Un valor no numérico en ``?especie=`` no debe filtrar ni fallar."""
        respuesta = self.client.get("/avistamientos/", {"especie": "abc"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn(self.ave, respuesta.context["especies"])

    def test_especie_numerica_filtra(self):
        """Un identificador numérico sí filtra por especie."""
        respuesta = self.client.get("/avistamientos/", {"especie": self.ave.pk})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(len(respuesta.context["avistamientos"]), 1)

    def test_filtros_con_byte_nulo_no_fallan(self):
        """PostgreSQL rechaza ``\\x00``; la vista debe descartarlo antes."""
        respuesta = self.client.get("/avistamientos/", {"zona": "a\x00b", "q": "\x00", "especie": "\x00"})
        self.assertEqual(respuesta.status_code, 200)
