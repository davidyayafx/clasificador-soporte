import unittest
from unittest import mock

import solucion


class TestClasificador(unittest.TestCase):
    """Las 4 pruebas minimas del reto, agrupadas por caso."""

    # Caso claro con prioridad alta: operación detenida y sin alternativa.
    def test_clara_prioridad_alta(self):
        ticket = {
            "id": "T03",
            "texto": ("El sistema de ventas se cierra al confirmar cualquier pedido. "
                      "Tenemos todas las cajas paradas y no hay otra forma de registrar pedidos."),
        }
        resultado = solucion.clasificar_ticket(ticket)

        self.assertEqual(resultado["categoria"], "falla_tecnica")
        self.assertEqual(resultado["prioridad"], "alta")
        self.assertFalse(resultado["revision"])
        self.assertIn("se cierra", resultado["motivo"])

    # Caso claro con prioridad normal: factura duplicada y la operación sigue.
    def test_clara_prioridad_normal(self):
        ticket = {
            "id": "T02",
            "texto": "Me llegaron dos facturas por la misma compra. ¿Me ayudan a revisar el cobro?",
        }
        resultado = solucion.clasificar_ticket(ticket)

        self.assertEqual(resultado["categoria"], "facturacion")
        self.assertEqual(resultado["prioridad"], "normal")
        self.assertFalse(resultado["revision"])
        self.assertIn("factura", resultado["motivo"])

    # Caso ambiguo: no se reconoce un área concreta y va a revisión.
    def test_ambigua_queda_en_revision(self):
        ticket = {
            "id": "T04",
            "texto": "Desde el cambio de ayer me sale un aviso y no me deja avanzar. ¿Me ayudan?",
        }
        resultado = solucion.clasificar_ticket(ticket)

        self.assertEqual(resultado["categoria"], "otro")
        self.assertEqual(resultado["prioridad"], "normal")
        self.assertTrue(resultado["revision"])
        self.assertIn("ambiguo", resultado["motivo"])

    # Texto con espacios: se resuelve antes del clasificador (el mock lo demuestra).
    def test_texto_vacio_no_llega_al_clasificador(self):
        # Si el clasificador se llamara, normalize se ejecutaria y lanzaria este error.
        with mock.patch("solucion.unicodedata.normalize", side_effect=Exception("no debio clasificar")):
            resultado = solucion.clasificar_ticket({"id": "T05", "texto": "   "})

        self.assertEqual(resultado["categoria"], "otro")
        self.assertEqual(resultado["prioridad"], "normal")
        self.assertTrue(resultado["revision"])
        self.assertIn("vacío", resultado["motivo"])

    # Cadena vacía: el mismo respaldo que los espacios, sin llamar al clasificador.
    def test_texto_cadena_vacia(self):
        resultado = solucion.clasificar_ticket({"id": "T06", "texto": ""})

        self.assertEqual(resultado["categoria"], "otro")
        self.assertEqual(resultado["prioridad"], "normal")
        self.assertTrue(resultado["revision"])

    # Salida inválida: categoría y prioridad inventadas, revision no booleana, motivo vacío.
    def test_respuesta_invalida_se_rechaza(self):
        respuesta_mala = {
            "categoria": "soporte",
            "prioridad": "urgente",
            "revision": "si",
            "motivo": "   ",
        }
        resultado = solucion.validar(respuesta_mala, "X01")

        self.assertEqual(resultado["id"], "X01")
        self.assertEqual(resultado["categoria"], "otro")
        self.assertEqual(resultado["prioridad"], "normal")
        self.assertTrue(resultado["revision"])
        self.assertIn("Revisión humana", resultado["motivo"])

    # Salida válida: el portero la deja pasar y conserva el id de entrada.
    def test_respuesta_valida_pasa_el_filtro(self):
        respuesta_buena = {
            "categoria": "acceso",
            "prioridad": "normal",
            "revision": False,
            "motivo": "El usuario no puede entrar.",
        }
        resultado = solucion.validar(respuesta_buena, "X02")

        self.assertEqual(resultado["id"], "X02")
        self.assertEqual(resultado["categoria"], "acceso")
        self.assertFalse(resultado["revision"])

    # Fallo del clasificador en un ticket: el lote sigue completo y en orden.
    def test_fallo_del_clasificador_no_pierde_el_lote(self):
        normalizar_original = solucion.unicodedata.normalize

        def normalizar_con_fallo(forma, texto):
            if "rompe" in texto:
                raise ValueError("falla simulada")
            return normalizar_original(forma, texto)

        lote = [
            {"id": "T01", "texto": "Cambié de celular y no puedo iniciar sesión."},
            {"id": "ROM01", "texto": "Este mensaje rompe el clasificador a propósito."},
            {"id": "T03", "texto": "El sistema se cierra y las cajas están paradas, no hay otra forma."},
        ]

        with mock.patch("solucion.unicodedata.normalize", side_effect=normalizar_con_fallo):
            resultados = [solucion.clasificar_ticket(ticket) for ticket in lote]

        self.assertEqual(len(resultados), 3)
        self.assertEqual([r["id"] for r in resultados], ["T01", "ROM01", "T03"])

        self.assertEqual(resultados[1]["categoria"], "otro")
        self.assertTrue(resultados[1]["revision"])
        self.assertIn("Falló el clasificador", resultados[1]["motivo"])

        # Los otros dos tickets no se pierden ni cambian.
        self.assertEqual(resultados[0]["categoria"], "acceso")
        self.assertFalse(resultados[0]["revision"])
        self.assertEqual(resultados[2]["prioridad"], "alta")


if __name__ == "__main__":
    unittest.main(verbosity=2)
