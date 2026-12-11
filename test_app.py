import json
import unittest

from app import app


class TestWeb(unittest.TestCase):
    """Pruebas de las dos paginas con el cliente de pruebas de Flask."""

    def setUp(self):
        self.cliente = app.test_client()

    # 1. GET /: responde 200 y muestra el formulario.
    def test_get_inicio_muestra_formulario(self):
        respuesta = self.cliente.get("/")
        html = respuesta.get_data(as_text=True)

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("Clasificar ticket", html)
        self.assertIn('name="texto"', html)

    # 2. POST / con T03: categoría y prioridad esperadas.
    def test_post_ticket_claro(self):
        respuesta = self.cliente.post(
            "/",
            data={
                "id": "T03",
                "texto": (
                    "El sistema de ventas se cierra al confirmar cualquier pedido. "
                    "Tenemos todas las cajas paradas y no hay otra forma de registrar pedidos."
                ),
            },
        )
        html = respuesta.get_data(as_text=True)

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("falla_tecnica", html)
        self.assertIn("alta", html)

    # 3. POST / con texto vacío: revisión humana.
    def test_post_ticket_vacio(self):
        respuesta = self.cliente.post("/", data={"id": "V01", "texto": "   "})
        html = respuesta.get_data(as_text=True)

        self.assertIn("otro", html)
        self.assertIn("normal", html)
        self.assertIn("requiere revisión humana", html)

    # 4. GET /lote: responde 200 y muestra la caja.
    def test_get_lote_muestra_caja(self):
        respuesta = self.cliente.get("/lote")
        html = respuesta.get_data(as_text=True)

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('<textarea', html)
        self.assertIn('name="lote"', html)

    # 5. POST /lote con dos tickets: la tabla respeta el orden (se busca en tbody).
    def test_post_lote_conserva_el_orden(self):
        tickets = [
            {"id": "T01", "texto": "No puedo iniciar sesión."},
            {"id": "T02", "texto": "Me llegaron dos facturas por la misma compra."},
        ]
        respuesta = self.cliente.post("/lote", data={"lote": json.dumps(tickets, ensure_ascii=False)})
        html = respuesta.get_data(as_text=True)

        # Los ids tambien aparecen en la caja de texto, asi que buscamos solo en la tabla.
        cuerpo_tabla = html.split("<tbody>", 1)[1]
        self.assertIn("T01", cuerpo_tabla)
        self.assertIn("T02", cuerpo_tabla)
        self.assertLess(cuerpo_tabla.find("T01"), cuerpo_tabla.find("T02"))

    # 6. POST /lote con JSON inválido: mensaje y ninguna tabla.
    def test_post_lote_json_invalido(self):
        respuesta = self.cliente.post("/lote", data={"lote": '[{"id": "T01", "texto": "hola"},]'})
        html = respuesta.get_data(as_text=True)

        self.assertIn("no es un JSON válido", html)
        self.assertNotIn("<table>", html)

    # 7. POST /lote sin "texto" en un elemento: se rechaza el lote completo.
    def test_post_lote_elemento_sin_texto(self):
        tickets = [{"id": "T01", "texto": "hola"}, {"id": "X2"}]
        respuesta = self.cliente.post("/lote", data={"lote": json.dumps(tickets)})
        html = respuesta.get_data(as_text=True)

        self.assertIn("El ticket 2", html)
        self.assertIn("«texto»", html)
        self.assertIn("Se rechaza todo el lote", html)
        self.assertNotIn("<table>", html)

    # 8. POST / con <script>: se escapa y no se ejecuta.
    def test_post_ticket_escapa_html(self):
        respuesta = self.cliente.post("/", data={"id": "X99", "texto": "<script>alert(1)</script>"})
        html = respuesta.get_data(as_text=True)

        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>alert(1)</script>", html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
