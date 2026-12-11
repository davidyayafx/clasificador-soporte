# Registro de IA

Este archivo reúne **cuatro intercambios reales** de la conversación de trabajo del proyecto.
Los primeros tres son resúmenes honestos (no transcripciones) de lo que pedí, lo que propuso la
IA y lo que terminé usando. El cuarto incluye el prompt y la respuesta literales, y ocurrió
ahora en esta sesión. La transcripción completa no se incluye en el repositorio.

- Repositorio: https://github.com/davidyayafx/clasificador-soporte
- App en vivo: https://clasificador-soporte.onrender.com
- Fecha del registro: 11 de diciembre de 2026

## Origen de los datos

| Origen | Qué es |
|---|---|
| Del reto | Las reglas de categorías, prioridad y revisión; los tickets T01 a T06 de `tickets.json`. |
| Preparado para probar | `ROM01` (fallo simulado), el diccionario `respuesta_mala`, los ids `X2` y `X99`, el JSON inválido con coma final y los lotes de prueba de los tests. |
| De esta conversación con IA | El plan, el código y las explicaciones de los cuatro intercambios de abajo. |

Todos los tickets y textos son ficticios. No se usan datos personales ni información de
terceros.

## Intercambio 1 — Plan de la capa web y arquitectura

**Qué le pedí (resumen).** Un plan para una capa web mínima con Flask: una página para
escribir un ticket y una caja para pegar varios en JSON. Sin base de datos, sin login, sin
JavaScript, sin React y sin Docker; reutilizando `clasificar_ticket` y fácil de explicar. Pedí
dos opciones con ventajas y desventajas, una recomendación, y que no escribiera código todavía.

**Qué propuso la IA.** Dos opciones: (A) una sola página y una ruta, con dos archivos;
(B) dos páginas con dos rutas y una plantilla `base.html` compartida con `extends` y `block`.
Recomendó la B por claridad. En ambas, el flujo era el mismo: leer el formulario, armar el
diccionario y llamar a `clasificar_ticket`; sin persistencia y con Jinja escapando el HTML.

**Qué conservé.** Flask, dos páginas con dos rutas (`/` y `/lote`), la reutilización de
`clasificar_ticket` sin copiar la lógica y la decisión de no usar base de datos, login ni
JavaScript.

**Qué ajusté o descarté, y por qué.** Descarté `base.html`, `extends` y `block`: preferí dos
plantillas completas e independientes, repitiendo el encabezado y los estilos, porque me
resulta más fácil de explicar. También fijé `app.py` en la raíz, que el lote acepte solo una
lista JSON, que un elemento inválido rechace todo el lote y que no haya botón de descarga.

**Cómo lo verifiqué.** Comparé el plan con los requisitos del reto. Después implementé primero
la página individual y la probé con el cliente de Flask y con el servidor local: `GET /`
respondió 200 y un ticket T03 salió como `falla_tecnica` / `alta`. Más tarde comprobé lo mismo
en la URL pública.

## Intercambio 2 — Página del lote y cambio de `for...else`

**Qué le pedí (resumen).** Agregar `GET` y `POST /lote` con una caja para el JSON,
`json.loads` dentro de `try/except`, mensajes claros para JSON inválido, JSON que no es lista,
lista vacía o elemento sin `"texto"` (rechazando todo el lote), tabla en el mismo orden,
conservar el texto pegado y enlaces entre las dos páginas. Sin `test_app.py` todavía y sin
tocar lo que ya funcionaba.

**Qué propuso la IA.** La ruta con esas validaciones en orden, los mensajes para cada caso, la
tabla con las cinco columnas y la caja que se vuelve a llenar con lo enviado. Para recorrer los
elementos usó un `for...else`.

**Qué conservé.** Las validaciones y sus mensajes, el rechazo del lote completo, la tabla en el
mismo orden, la conservación del JSON en la caja y los enlaces entre páginas.

**Qué ajusté o descarté, y por qué.** Cambié el `for...else` por la variable `todos_validos`
porque el `else` de un `for` se lee como "si no hay elementos", pero en realidad significa "si
no hubo `break`"; con la bandera el código se lee de arriba abajo. También corregí el texto de
ayuda (el id es opcional y se usa `SIN_ID`) y cambié las comillas del mensaje de error por
«texto» para que se vieran bien en la página.

**Cómo lo verifiqué.** Envié un lote de tres tickets (claro, ambiguo y con texto vacío) y
comprobé el orden T03, T04, T05 con sus resultados. Probé además JSON inválido, lista vacía,
elemento sin `"texto"` y elemento que no es objeto: en todos apareció el mensaje de error, no
la tabla, y el texto pegado seguía en la caja.

### Extracto literal de este intercambio

Prompt exacto (recortado con [...]):

> Ajuste 1: en app.py, cambia el for...else por una variable todos_validos, para que se lea de
> arriba a abajo. [...] Explícame el cambio en simple.

Fragmento literal de la respuesta:

> El `for...else` de Python se lee raro: ese `else` **no** significa "si no hay elementos",
> sino "si el `for` terminó sin un `break`". Cualquiera que lea el código por primera vez se
> enreda. Ahora se lee de arriba abajo: [...]

## Intercambio 3 — Pruebas de la web y despliegue en Render

**Qué le pedí (resumen).** Ocho pruebas con `unittest` y `app.test_client()` (sin pytest):
páginas 200, ticket claro, texto vacío, caja del lote, orden de dos ids, JSON inválido,
elemento sin `"texto"` y `<script>` escapado. Para el orden pedí buscar solo dentro de
`<tbody>`, porque los ids también aparecen en la caja de texto. Después, preparar el despliegue
en Render.

**Qué propuso la IA.** Una clase de pruebas con `setUp`, usando `assertIn` y `assertLess`, y
para el despliegue `requirements.txt` con Flask y gunicorn, un `Procfile` con
`web: gunicorn app:app` y una sección nueva en el README con los pasos.

**Qué conservé.** Las ocho pruebas, el uso de `unittest` y del cliente de Flask, el recorte del
HTML desde `<tbody>` para comprobar el orden, las versiones fijas y el `Procfile`.

**Qué ajusté o descarté, y por qué.** No usé pytest ni agregué dependencias de prueba. En el
README cambié la salida de las pruebas por un resumen (16 pruebas) en lugar de las 16 líneas.
Para fijar la versión de Python agregué `.python-version` con `3.12.10`, porque Render hoy crea
los servicios con 3.14.10 y yo probé con 3.12.10; confirmé en la documentación de Render que
lee ese archivo solo. El despliegue lo hice yo en la página de Render, no la IA.

**Cómo lo verifiqué.** `python -m unittest discover -v` da 16 pruebas en verde. En la app
publicada comprobé `GET /lote` (200 y la caja presente) y un `POST /` con T03 (`falla_tecnica`
y `alta`).

## Intercambio 4 — Clasificación de un ticket ficticio (realizado ahora)

Este intercambio ocurrió **ahora**, el 11 de diciembre de 2026, en esta conversación de
OpenCode. El historial completo de la sesión lo respalda.

**Prompt exacto** (el texto del pedido, unido en una línea):

```
Pide al chat que clasifique este ticket ficticio en el JSON del reto (categoria, prioridad, revision, motivo): "El cliente pide cambiar el correo donde llegan sus facturas, pero su cuenta sigue activa y puede seguir operando."
```

**Respuesta exacta del chat.**

```json
{
  "categoria": "facturacion",
  "prioridad": "normal",
  "revision": false,
  "motivo": "El cliente pide cambiar el correo de envío de las facturas; la cuenta sigue activa y puede operar sin problema."
}
```

**Qué conservé.** La categoría `facturacion`, la prioridad `normal` y `revision: false`: el
mensaje habla de facturas y la cuenta no está bloqueada, así que no cumple la regla de alta.
También conservé la idea del motivo.

**Qué ajusté o descarté, y por qué.** Recorté el motivo a una línea, como el resto de los
motivos del programa: "Solicita cambiar el correo de envío de facturas; la operación sigue
activa." No descarté nada más.

**Cómo lo verifiqué.** Pasé la respuesta ajustada por `validar()` con el id `F02`: devolvió
`facturacion`, `normal`, `revision: false`, el motivo recortado y el id de la entrada. Además,
`clasificar_ticket()` con el mismo texto devolvió la misma categoría, prioridad y revisión (el
motivo es otro, generado por las reglas), así que la respuesta del chat y el programa coinciden
en los campos que importan.

## Nota sobre este registro

- Los cuatro intercambios ocurrieron en esta conversación. Los tres primeros están resumidos,
  no copiados; el cuarto incluye el prompt y la respuesta literales.
- El cuarto intercambio se realizó el 11 de diciembre de 2026 en esta sesión de OpenCode; su
  historial completo está allí.
- Los tickets son ficticios: los seis del reto y los que preparé para las pruebas.
- No se incluyen datos personales, correos ni conversaciones con terceros.
