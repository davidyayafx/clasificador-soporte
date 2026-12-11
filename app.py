import json

from flask import Flask, render_template, request

from solucion import clasificar_ticket

app = Flask(__name__)


# Una sola ruta atiende la página: GET la dibuja vacía y POST clasifica lo que llegó.
@app.route("/", methods=["GET", "POST"])
def inicio():
    """Muestra el formulario y, cuando se envía, el resultado del ticket."""
    id_enviado = ""
    texto_enviado = ""
    resultado = None

    if request.method == "POST":
        # request.form trae los campos del navegador; el id se recorta y el texto se deja tal cual.
        id_enviado = request.form.get("id", "").strip()
        texto_enviado = request.form.get("texto", "")

        # Sin id se usa SIN_ID: la web no inventa identificadores, solo aplica el respaldo del reto.
        ticket = {
            "id": id_enviado or "SIN_ID",
            "texto": texto_enviado,
        }
        resultado = clasificar_ticket(ticket)

    return render_template(
        "index.html",
        resultado=resultado,
        id_enviado=id_enviado,
        texto_enviado=texto_enviado,
    )


# Página aparte para el lote: así el formulario individual y sus errores no se mezclan.
@app.route("/lote", methods=["GET", "POST"])
def lote():
    """Muestra la caja de JSON y, cuando se envía, la tabla de resultados."""
    texto_json = ""
    resultados = None
    error = ""

    if request.method == "POST":
        texto_json = request.form.get("lote", "")

        # Un JSON mal pegado no debe tumbar la página: se avisa y no se clasifica nada.
        try:
            tickets = json.loads(texto_json)
        except json.JSONDecodeError:
            error = "El texto no es un JSON válido. Revisa comas, comillas y corchetes."
        else:
            if not isinstance(tickets, list):
                error = "El JSON debe ser una lista de tickets entre corchetes [ ]."
            elif len(tickets) == 0:
                error = "La lista está vacía: agrega al menos un ticket."
            else:
                # Primero se revisa todo el lote: un elemento malo lo rechaza completo.
                todos_validos = True
                for posicion, ticket in enumerate(tickets, start=1):
                    if not isinstance(ticket, dict) or "texto" not in ticket:
                        error = (
                            "El ticket " + str(posicion) + " no es un objeto con la llave "
                            "«texto». Se rechaza todo el lote."
                        )
                        todos_validos = False
                        break

                if todos_validos:
                    resultados = [clasificar_ticket(ticket) for ticket in tickets]

    return render_template(
        "lote.html",
        texto_json=texto_json,
        resultados=resultados,
        error=error,
    )


if __name__ == "__main__":
    # Servidor de desarrollo solo para local; en Render arranca gunicorn.
    app.run(debug=True)
