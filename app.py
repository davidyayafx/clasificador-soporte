from flask import Flask, render_template, request

from solucion import clasificar_ticket

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def inicio():
    """Muestra el formulario y, cuando se envía, el resultado del ticket."""
    id_enviado = ""
    texto_enviado = ""
    resultado = None

    if request.method == "POST":
        id_enviado = request.form.get("id", "").strip()
        texto_enviado = request.form.get("texto", "")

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


if __name__ == "__main__":
    app.run(debug=True)
