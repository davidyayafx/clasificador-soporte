# Clasificador de solicitudes de soporte

Programa pequeño en Python que lee una lista de tickets (`id` y `texto`), sugiere a qué área
mandar cada uno y marca cuáles necesitan revisión de una persona. Devuelve otra lista JSON
en el mismo orden.

## Archivos del proyecto

| Archivo | Para qué sirve |
|---|---|
| `solucion.py` | El programa: valida, clasifica y arma la salida. |
| `test_solucion.py` | Las pruebas mínimas del reto con `unittest`. |
| `app.py` | La web con Flask: rutas `/` y `/lote`. |
| `templates/` | Las dos páginas HTML (`index.html` y `lote.html`). |
| `test_app.py` | Pruebas de las páginas con el cliente de Flask. |
| `requirements.txt` | Dependencias que instala Render (Flask y gunicorn). |
| `Procfile` | Línea de arranque que usa Render. |
| `tickets.json` | Entrada de ejemplo (6 tickets). |
| `salida.json` | Salida que genera el programa. |
| `README.md` | Este documento. |

## Requisitos

- Python 3.10 o superior (probado con Python 3.12.10).
- El clasificador y sus pruebas usan solo la librería estándar.
- La versión web necesita Flask y gunicorn: `pip install -r requirements.txt`.
- No se necesitan credenciales ni conexión a internet.

## Cómo ejecutar

Desde la carpeta del proyecto:

```
python solucion.py
```

El programa lee `tickets.json`, escribe `salida.json` y muestra un resumen por pantalla:

```
T01 acceso normal automático
T02 facturacion normal automático
T03 falla_tecnica alta automático
T04 otro normal revisión
T05 otro normal revisión
T06 otro normal automático
```

Resultado esperado en `salida.json`:

| id | categoria | prioridad | revision |
|---|---|---|---|
| T01 | acceso | normal | false |
| T02 | facturacion | normal | false |
| T03 | falla_tecnica | alta | false |
| T04 | otro | normal | true |
| T05 | otro | normal | true |
| T06 | otro | normal | false |

Ejemplo de un registro de la salida:

```json
{
  "id": "T03",
  "categoria": "falla_tecnica",
  "prioridad": "alta",
  "revision": false,
  "motivo": "Se clasifica como falla_tecnica: la operación está detenida («se cierra») y no hay alternativa."
}
```

Para probar mensajes nuevos basta con editar `tickets.json` y volver a ejecutar; la lógica es
la misma para cualquier lista con `id` y `texto`.

## Pruebas

```
python -m unittest -v test_solucion.py
```

Salida esperada:

```
test_ambigua_queda_en_revision (test_solucion.TestClasificador.test_ambigua_queda_en_revision) ... ok
test_clara_prioridad_alta (test_solucion.TestClasificador.test_clara_prioridad_alta) ... ok
test_clara_prioridad_normal (test_solucion.TestClasificador.test_clara_prioridad_normal) ... ok
test_fallo_del_clasificador_no_pierde_el_lote (test_solucion.TestClasificador.test_fallo_del_clasificador_no_pierde_el_lote) ... ok
test_respuesta_invalida_se_rechaza (test_solucion.TestClasificador.test_respuesta_invalida_se_rechaza) ... ok
test_respuesta_valida_pasa_el_filtro (test_solucion.TestClasificador.test_respuesta_valida_pasa_el_filtro) ... ok
test_texto_cadena_vacia (test_solucion.TestClasificador.test_texto_cadena_vacia) ... ok
test_texto_vacio_no_llega_al_clasificador (test_solucion.TestClasificador.test_texto_vacio_no_llega_al_clasificador) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.002s

OK
```

Qué cubre cada prueba:

| Caso del reto | Prueba |
|---|---|
| 1. Solicitud clara | `test_clara_prioridad_alta` y `test_clara_prioridad_normal` |
| 2. Solicitud ambigua | `test_ambigua_queda_en_revision` |
| 3. Texto vacío o con espacios | `test_texto_vacio_no_llega_al_clasificador` y `test_texto_cadena_vacia` |
| 4. Respuesta inválida o fallo del clasificador | `test_respuesta_invalida_se_rechaza`, `test_respuesta_valida_pasa_el_filtro` y `test_fallo_del_clasificador_no_pierde_el_lote` |

Para ver cómo se comporta una prueba cuando falla, cambia un valor esperado en
`test_solucion.py` (por ejemplo `"alta"` por `"normal"`) y vuelve a correr el comando: aparece
un `AssertionError` con lo esperado y lo obtenido. Después se devuelve el cambio.

## Cómo desplegar en Render

El proyecto ya tiene lo necesario para desplegarse: `requirements.txt` con las dependencias y
`Procfile` con la orden de arranque. El despliegue se hace desde la página de Render; no hay
que subir archivos a mano ni tocar este computador.

Antes de desplegar, la app se puede probar en local con `pip install -r requirements.txt` y
`python app.py` (gunicorn no funciona en Windows; en Render sí, porque el servidor es Linux).

1. **Crear cuenta.** Entra a https://render.com y regístrate con tu cuenta de GitHub. No hace
   falta tarjeta para el plan gratis.
2. **Conectar el repositorio.** En el panel de Render, *New > Web Service*, elige *Build and
   deploy from a Git repository* y autoriza a Render para ver tus repositorios. Selecciona
   `clasificador-soporte` y la rama `main`.
3. **Build command:** `pip install -r requirements.txt`. Ahí Render instala Flask y gunicorn.
4. **Start command:** `gunicorn app:app`. Es la misma línea que está en el `Procfile`. Si
   Render ya la toma del archivo, no hay que escribir nada.
5. **Variables de entorno:** ninguna por ahora. La app no usa claves ni base de datos, así que
   ese apartado se deja vacío.
6. **Cómo saber si funcionó.** Cuando el primer build termine, Render muestra una URL parecida
   a `https://clasificador-soporte.onrender.com`. Ábrela, envía un ticket y prueba también
   `/lote`. Si las dos páginas cargan y clasifican, el despliegue quedó bien. Desde ese momento,
   cada `git push` a `main` vuelve a desplegar automáticamente.
7. **Si la página tarda en abrir.** En el plan gratis, el servicio se duerme después de 15
   minutos sin visitas y tarda alrededor de un minuto en despertar. Mientras arranca, Render
   muestra una página de carga: espera y recarga, no está roto. Si en cambio ves un error de
   build, revisa el log en Render y confirma que el Start Command sea `gunicorn app:app`.

`debug=True` solo se activa cuando corres `python app.py` en tu computador; gunicorn no lo usa.
No hay `host="0.0.0.0"` ni credenciales en el código.

## Modo de IA elegido

**Simulación local, sin credenciales.** El "modelo" son reglas de palabras clave dentro de
`clasificar_ticket()` en `solucion.py`: quita tildes, busca frases conocidas, decide la
categoría y exige dos condiciones para la prioridad alta (operación detenida **y** sin
alternativa). No se envía nada a internet y no hay claves en el código.

La simulación pasa por el mismo `validar()` que pasaría una respuesta real de un modelo, así
que una salida inválida se detecta igual en los dos casos.

No hay modelo en vivo conectado. Si más adelante se conecta, la idea es sencilla: una
variable de entorno con el modo (`IA_MODO=vivo`) y otra con la clave del servicio, sin
escribir secretos en el repositorio. Solo se reemplazaría el bloque de reglas por la llamada
al modelo, conservando `validar()`.

### Qué preparé yo y qué viene de un chat

| Origen | Pieza |
|---|---|
| Datos del reto | Los 6 tickets de `tickets.json` (T01 a T06). |
| Preparado por mí para probar | El ticket `ROM01` del test de fallo, el diccionario `respuesta_mala` del test de respuesta inválida y las palabras clave del clasificador. |
| Respuesta real de un chat de IA | 

```text
Ticket ficticio: 
ID: F01

Texto: "El cliente pide cambiar el correo donde llegan sus facturas, pero su cuenta sigue activa y puede seguir operando."

Prompt que le envié al chat:
Clasifica este ticket de soporte en un JSON con las claves: categoria ("acceso", "facturacion", "falla_tecnica", "otro"), prioridad ("alta" solo si la operación está detenida y sin alternativa; si no, "normal"), revision (booleano true/false) y motivo (texto breve basado en el mensaje).
Ticket: "El cliente pide cambiar el correo donde llegan sus facturas, pero su cuenta sigue activa y puede seguir operando."

Respuesta del chat:
{
  "categoria": "facturacion",
  "prioridad": "normal",
  "revision": false,
  "motivo": "Solicita cambiar el correo de envío de facturas y la operación continúa normal."
}

Qué conservé / ajusté / descarté:
Conservé: la categoría facturacion, la prioridad normal y revision: false, porque habla de facturas y la operación no está detenida.
Ajusté: el texto del motivo para que sea corto y coincida con el estilo del resto de mi programa.
Descarté: depender directamente del JSON del chat sin pasar por validar(), ya que en mi código toda salida pasa por validar() para garantizar tipos y reglas.

Cómo lo verifiqué:
Revisé que las claves y tipos coincidieran con las reglas del reto (categoria válida, prioridad válida, revision booleana y motivo con texto) y confirmé que al pasar un diccionario con ese formato por validar() en solucion.py se acepta correctamente.
```

## Registro breve de IA

Tabla para completar con cada intercambio. Las filas están basadas en el trabajo real de este
proyecto; los huecos se llenan al momento de entregar.

| # | Qué pedí | Qué conservé | Qué ajusté | Qué descarté | Cómo lo verifiqué |
|---|---|---|---|---|---|
| 1 | Un plan simple para el reto, sin arquitectura complicada | El plan de 3 funciones y el orden: texto vacío, clasificar, validar | Nada en esta etapa | Clases y patrones de diseño | Comparé el plan con las reglas del reto |
| 2 | El código con solo 3 funciones | `validar()`, `clasificar_ticket()` y `main()` | La lista de palabras clave | Un cuarto módulo o clase para el clasificador | Ejecuté `python solucion.py` y revisé los 6 resultados |
| 3 | Que el `motivo` citara la palabra clave | La idea de mostrar la frase encontrada | El `if any(...)` por `next(...)` para tener el valor | Un recorte del texto original | Volví a ejecutar y comparé `salida.json` |
| 4 | Las 4 pruebas mínimas con `unittest` | Un archivo aparte con `unittest` | Agregué variantes (texto vacío y respuesta válida) | Dependencias externas como `pytest` | `python -m unittest -v test_solucion.py` → 8 pruebas OK |
| 5 | Respuesta real de un chat ante un ticket ficticio (F01) | Categoría facturacion, prioridad normal y revision: false | Resumí el motivo para que sea corto y del mismo estilo del código | Depender directo de la respuesta del chat sin pasar por validar() | Revisé campos y tipos según el reto y comprobé que validar() lo acepta |

## Decisión técnica

**Validar la salida del clasificador antes de usarla, con respaldo fijo
(`otro` / `normal` / `revision=True`).**

Razón: el clasificador puede fallar, devolver una categoría inventada o un `revision` como
texto. Si eso llegara a la salida, el equipo de soporte recibiría un ticket en el área
equivocada sin darse cuenta. Con `validar()` el programa solo entrega datos que cumplen las
reglas y, cuando algo no sirve, manda el ticket a revisión humana en vez de romperse. La
prueba `test_respuesta_invalida_se_rechaza` demuestra ese comportamiento.

## Mejora pendiente

**Comparar palabras completas en lugar de trozos de texto.**

Hoy la búsqueda usa `palabra in texto`, así que `"error"` también coincide dentro de
`"terror"` o `"clave"` dentro de `"clavel"`. Eso puede mandar un ticket a la categoría
equivocada. La priorizaría porque es un cambio pequeño (comparar listas de palabras o usar
límites de palabra), no toca la estructura del programa y se puede cubrir con una prueba
nueva. Después de eso, lo siguiente sería ampliar los sinónimos del clasificador.

## Limitaciones conocidas

- "Ambiguo" hoy significa "no se reconoció ninguna palabra clave": un mensaje confuso que
  mencione "factura" se clasifica como `facturacion` sin revisión.
- El orden de las categorías decide los empates (acceso, luego facturación, luego falla
  técnica).
- Un elemento de `tickets.json` que no sea un objeto con `id` y `texto` puede cortar el lote;
  el formato del reto siempre lo cumple.
- El modelo en vivo no está implementado.
