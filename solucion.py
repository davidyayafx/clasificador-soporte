# Núcleo del reto: clasifica un ticket y valida la respuesta sin depender de Flask.
import json
import unicodedata


# Listas cerradas y palabras clave: el "modelo" simulado es determinista y sin credenciales.
CATEGORIAS = {"acceso", "facturacion", "falla_tecnica", "otro"}
PRIORIDADES = {"alta", "normal"}

# Palabras que usa el clasificador simulado.
PALABRAS = {
    "acceso": ("contrasena", "iniciar sesion", "login", "no puedo entrar",
               "usuario", "clave", "ingresar"),
    "facturacion": ("factura", "cobro", "cobraron", "pago", "pagar",
                    "devolucion", "recibo", "precio"),
    "falla_tecnica": ("se cierra", "se cae", "se bloquea", "no funciona",
                      "falla", "error", "lento", "no carga"),
}

PALABRAS_MEJORA = ("agregar una opcion", "agregar una funcion", "sugerencia",
                   "mejora", "cambiar el color", "nueva funcionalidad")

PALABRAS_DETENIDO = ("parado", "paradas", "detenido", "no puedo registrar",
                     "no puedo vender", "no puedo atender", "se cierra",
                     "se cae", "bloqueado", "no funciona nada")

PALABRAS_SIN_ALTERNATIVA = ("no hay otra forma", "no hay otra manera",
                            "sin alternativa", "no hay plan b",
                            "no tenemos otra", "no hay otra opcion")


# El portero: existe porque el clasificador puede fallar o inventar datos.
# Revisa categoría, prioridad, revision booleano y motivo con texto antes de dejar pasar la tarjeta.
def validar(respuesta, id_ticket):
    """Revisa la salida del clasificador. Si algo no sirve, manda a revisión humana."""
    error = ""

    if not isinstance(respuesta, dict):
        error = "la respuesta del clasificador no es un objeto."
    elif not isinstance(respuesta.get("categoria"), str) or respuesta["categoria"] not in CATEGORIAS:
        error = "la categoría no es una de las permitidas."
    elif not isinstance(respuesta.get("prioridad"), str) or respuesta["prioridad"] not in PRIORIDADES:
        error = "la prioridad no es una de las permitidas."
    elif not isinstance(respuesta.get("revision"), bool):
        error = "el campo revision no es verdadero/falso."
    elif not isinstance(respuesta.get("motivo"), str) or respuesta["motivo"].strip() == "":
        error = "el motivo está vacío o no es texto."

    if error:
        return {
            "id": id_ticket,
            "categoria": "otro",
            "prioridad": "normal",
            "revision": True,
            "motivo": "Revisión humana: " + error,
        }

    return {
        "id": id_ticket,
        "categoria": respuesta["categoria"],
        "prioridad": respuesta["prioridad"],
        "revision": respuesta["revision"],
        "motivo": respuesta["motivo"].strip(),
    }


# Cuatro pasos: vacío sin llamar al clasificador, reglas locales, ambigüedad a revisión
# y validación; el try/except evita que un ticket tumbe el lote.
def clasificar_ticket(ticket):
    """Resuelve un ticket completo: texto vacío, clasificación simulada y validación."""
    id_ticket = ticket.get("id", "SIN_ID")
    texto = ticket.get("texto")

    # 1. Texto vacío o solo espacios: se resuelve aquí, sin llamar al clasificador.
    if not isinstance(texto, str) or texto.strip() == "":
        return {
            "id": id_ticket,
            "categoria": "otro",
            "prioridad": "normal",
            "revision": True,
            "motivo": "El mensaje llegó vacío o solo con espacios.",
        }

    try:
        # 2. Clasificador simulado con reglas de palabras clave.
        limpio = unicodedata.normalize("NFD", texto.lower())
        limpio = "".join(letra for letra in limpio if unicodedata.category(letra) != "Mn")

        respuesta = None

        clave_mejora = next((palabra for palabra in PALABRAS_MEJORA if palabra in limpio), None)

        if clave_mejora:
            respuesta = {
                "categoria": "otro",
                "prioridad": "normal",
                "revision": False,
                "motivo": "Petición clara de mejora («" + clave_mejora + "»), fuera de soporte.",
            }
        else:
            for categoria, palabras in PALABRAS.items():
                clave = next((palabra for palabra in palabras if palabra in limpio), None)
                if clave:
                    detenido = any(palabra in limpio for palabra in PALABRAS_DETENIDO)
                    sin_alternativa = any(palabra in limpio for palabra in PALABRAS_SIN_ALTERNATIVA)
                    if detenido and sin_alternativa:
                        prioridad = "alta"
                        motivo = "Se clasifica como " + categoria + ": la operación está detenida («" + clave + "») y no hay alternativa."
                    else:
                        prioridad = "normal"
                        motivo = "Se clasifica como " + categoria + " por la frase «" + clave + "» del mensaje."
                    respuesta = {
                        "categoria": categoria,
                        "prioridad": prioridad,
                        "revision": False,
                        "motivo": motivo,
                    }
                    break

        # 3. Si no se reconoció nada, el mensaje es ambiguo.
        if respuesta is None:
            respuesta = {
                "categoria": "otro",
                "prioridad": "normal",
                "revision": True,
                "motivo": "El mensaje es ambiguo: no se identifica un área concreta.",
            }

        return validar(respuesta, id_ticket)

    except Exception as error:
        # 4. Si el clasificador falla, no se pierde el ticket ni el resto del lote.
        return {
            "id": id_ticket,
            "categoria": "otro",
            "prioridad": "normal",
            "revision": True,
            "motivo": "Falló el clasificador: " + str(error),
        }


def main():
    """Lee los tickets, procesa cada uno y guarda la lista de resultados."""
    # Leer, procesar y escribir: el orden de entrada se conserva en la salida.
    with open("tickets.json", encoding="utf-8") as archivo:
        tickets = json.load(archivo)

    resultados = [clasificar_ticket(ticket) for ticket in tickets]

    with open("salida.json", "w", encoding="utf-8") as archivo:
        json.dump(resultados, archivo, ensure_ascii=False, indent=2)

    for resultado in resultados:
        print(resultado["id"], resultado["categoria"], resultado["prioridad"],
              "revisión" if resultado["revision"] else "automático")


if __name__ == "__main__":
    main()
