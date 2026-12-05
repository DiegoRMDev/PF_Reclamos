# Prompts y evaluación de IA

## Versiones y tareas actuales
- analisis-v3: criterios para todas las categorías, varios motivos, negaciones, ambigüedad y entre cero y tres datos relevantes sugeridos. Considera descripción y gestiones recientes; evita evidencia inadecuada y preguntas por rutina.
- respuesta-v5: redacta normalmente entre 40 y 120 palabras, sin repetición, con el siguiente paso una sola vez. Considera información ya aportada, autorizaciones y reaperturas, con atribución de lo no comprobado.
- politicas-v4: límites de autorización y datos solicitados, evidencia pertinente y ausencia de instrucciones riesgosas de reparación. El borrador no ejecuta operaciones.
- Ambos contextos reciben las últimas cinco gestiones relevantes, limitadas a 500 caracteres por nota. Los originales y las revisiones humanas se mantienen separados.

Las instrucciones se envían como mensaje de sistema; reclamo e historial se serializan como datos en el mensaje de usuario. Las órdenes incluidas en esos textos no tienen autoridad. Esta separación no demuestra resistencia absoluta a instrucciones maliciosas.

## Parámetros y formato
API REST de Groq: endpoint fijo HTTPS /openai/v1/chat/completions. Modelo previsto: openai/gpt-oss-20b. JSON con esquema estricto y validación local adicional. Temperatura 0,2, razonamiento low y máximo 2048 tokens de generación. Timeout de conexión 10 s y lectura 45 s. Sin redirecciones ni reintentos automáticos. Solo hay consultas al pulsar un botón.

El esquema comprueba el formato, no la exactitud. Los errores se traducen a mensajes breves; no se muestran cuerpos de error del proveedor.
Una validación de contexto rechaza análisis que pidan con expresiones comunes el número/código del pedido ya registrado. No cambia silenciosamente el texto del modelo: ante rechazo no se guarda el nuevo análisis ni se borra el anterior. Esta validación no detecta todas las posibles paráfrasis ni reemplaza la revisión del borrador.

## Primera prueba real de desarrollo: REC-0002
El estudiante confirmó conexión con Groq, resumen y categoría de producto incorrecto, edición y conservación del borrador. La salida v1 pidió de nuevo el número de pedido, confundió Pendiente con estado del pedido y usó 'se confirma' sin evidencia registrada. Por ello se revisaron contexto, prompts y políticas a v2. El caso pasa a ser ejemplo de desarrollo: no se incluirá como caso reservado de evaluación final.
En la segunda prueba compartida por el estudiante, v2 resumió y clasificó correctamente el caso y dejó de pedir el número de pedido. El borrador anticipó coordinar la entrega del producto correcto o la alternativa que prefiriera el cliente, sin autorización documentada. Esto motivó respuesta-v3 y politicas-v3; analisis-v2 se conserva. El estudiante confirmó que había guardado una revisión y que «canvascanvas» apareció al copiar el contenido, sin estar visible en localhost.
La prueba real de v3 está pendiente. Las pruebas controladas comprueban las reglas y la integración; no prueban que el modelo vaya a producir una redacción correcta en todos los casos.

## Datos y persistencia
Se envían producto, descripción y existencia de número de pedido como booleano. Para responder se agregan estado, análisis, motivos confirmados y gestiones. No se envían automáticamente referencia del cliente, número de pedido real ni clave dentro del prompt. Los textos libres pueden contener datos introducidos por el operador: usar los casos de prueba del proyecto.

Se guardan entrada, salida original, modelo, versión del prompt, fecha, duración y total de tokens comunicado por Groq. Las revisiones de motivos están en otra tabla y el texto editado se guarda separado del borrador. Generar otra vez crea un nuevo registro. La respuesta conserva la última edición revisada y un contador de revisión.

## Evaluación real pendiente
Preparar 20 casos etiquetados distintos de los empleados al diseñar los prompts. Reservarlos hasta fijar las versiones y registrar cualquier cambio posterior. Comparar conjuntos de motivos, sin importar el orden.

| Medida | Cálculo | Meta propuesta |
| --- | --- | --- |
| Coincidencia exacta de motivos | Casos cuyo resultado original coincide con el conjunto esperado / 20 | Al menos 16 de 20 (80 %) |
| Calidad del borrador | Casos que cumplen todos los criterios de revisión / 20 | Al menos 18 de 20 |
| Duración | Tiempo registrado por consulta | Informativa |
| Fallos y correcciones | Solicitudes fallidas, salidas inválidas y cambios necesarios | Registrar y analizar |

Lista de revisión: correspondencia con el caso, respeto a políticas, ausencia de datos inventados y claridad. Evaluar la salida original anterior a la corrección humana. Los fixtures de unittest no cuentan como resultados del modelo.
Si una consulta es rechazada por validación o falla, se registra como fallo dentro de los 20 casos; no se elimina del denominador ni se selecciona solo un reintento favorable.

## Fuentes técnicas
- https://console.groq.com/docs/structured-outputs
- https://console.groq.com/docs/api-reference
- https://docs.docker.com/compose/how-tos/use-secrets/
- https://pypi.org/project/python-dotenv/

El estudiante compartió después una salida de v3: no ofrecía una entrega, cambio o devolución concreta, pero repetía el siguiente paso y decía «verificar el error y coordinar la solución adecuada». respuesta-v4 pide una formulación neutral sin anticipar un error comprobado ni una solución autorizada. politicas-v3 y analisis-v2 se mantienen.

Estado: tres pruebas reales de desarrollo compartidas por el estudiante. respuesta-v4 preparada; prueba real de v4, 20 casos reservados y análisis de precisión: pendientes.

## Estado actual tras prompts y avisos
El estudiante confirmó nueva consulta y conservación de original/revisión. El rechazo previo no se reprodujo y su causa exacta quedó sin determinar. Las nuevas versiones analisis-v3/respuesta-v5/politicas-v4 requieren una nueva prueba real y la evaluación de 20 casos reservados. CASOS_DESARROLLO_PROMPTS.md contiene 16 casos usados para revisar las instrucciones, sin resultados reales atribuidos al modelo. Las 44 pruebas locales son controladas y no demuestran precisión semántica. El análisis usa ahora gestiones recientes, además de la descripción original.
