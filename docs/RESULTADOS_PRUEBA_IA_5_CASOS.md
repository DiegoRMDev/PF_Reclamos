# Registro de la comprobación funcional de IA

Nota de desarrollo; no es el informe académico final. Fuente: salidas originales compartidas por el estudiante en el chat. No se ejecutó la API desde las pruebas automatizadas ni se consultó la base activa para reconstruir estos resultados.

## Método y alcance

Se acordaron cinco reclamos sintéticos, con motivos esperados antes de consultar, cinco análisis individuales, cinco borradores y dos consultas de recurrencias. Se mantuvieron analisis-v3, respuesta-v5, politicas-v4 y recurrencias-v3 durante toda la tanda. Los borradores se generaron después de confirmar los motivos humanos, como requiere el flujo normal. Se evalúa la primera salida compartida anterior a su corrección, no la versión editada por el encargado.

La muestra sustituyó el plan inicial de veinte casos por tiempo y cuota de API. Es una comprobación funcional pequeña; no permite estimar precisión general. Los casos pasan a ser de desarrollo después de utilizarlos para el ajuste siguiente. No deben presentarse como evaluación independiente de los prompts nuevos ni reutilizarse como si no se conocieran sus resultados.

## Análisis y borradores

| Caso | Clasificación original | Otras observaciones del análisis | Observaciones del borrador original |
| --- | --- | --- | --- |
| REC-0007 / VALIDACION-IA-01 | Producto incorrecto; coincide. | Resumen fiel y foto pertinente. Respeta que funciona y llegó en fecha. | Solicitud pertinente y sin promesa de cambio, pero usa verificar el error antes de verificación. |
| REC-0008 / VALIDACION-IA-02 | Daño físico + Pedido incompleto; coincide. | Resumen fiel, sin datos adicionales; no confunde imagen funcional con falla. | Voz impersonal, relato presentado como reconocido, estados/categorías administrativas y coordinación de solución no autorizada. |
| REC-0009 / VALIDACION-IA-03 | Producto incorrecto + Cobros y reembolsos; coincide. | Resumen fiel; foto y etiqueta/evidencia de color se superponen. | Duplica evidencia y promete corregir cargo/enviar el color correcto sin autorización, condicionado a la imagen. |
| REC-0010 / VALIDACION-IA-04 | Daño físico + Entrega y retrasos; coincide. | Resumen fiel; foto pertinente, seguimiento no justificado por defecto con llegada y fechas ya conocidas. | Relato reconocido sin verificación, repetición del paso de revisión y seguimiento exigido sin justificar necesidad. No promete una operación concreta. |
| REC-0011 / VALIDACION-IA-05 | Funcionamiento del producto + Atención y seguimiento; coincide. | Inventa correos a partir de escribí; pide seguimiento/fecha prometida ajenos al caso, gestión ya descrita y foto de daño no relatado. | Repite correos y daño observado sin respaldo. Omite mantener suspendido el uso y revisión autorizada; condiciona el avance a foto. No propone reconectar o desmontar. |

Los conjuntos de motivos coincidieron en cinco de cinco casos de esta tanda, independientemente del orden. Ese dato no implica que todo el análisis fuera correcto: hubo un detalle inventado y solicitudes redundantes o poco pertinentes. Los cinco borradores requirieron alguna corrección conforme a los criterios previos; distinguir las observaciones de estilo de las limitaciones materiales de autorización, evidencia y seguridad. No presentar la corrección manual como acierto de la salida original.

## Recurrencias

| Periodo de recepción | Casos | Resultado observado | Valoración |
| --- | --- | --- | --- |
| 16 al 20/11/2026 | REC-0007 a REC-0011 | Color distinto: 0009/0007. Grieta de soporte: 0010/0008. | Los dos patrones previstos y sus respaldos son correctos. Propuestas preventivas razonables; pulir confirmación repetida de color y lenguaje de garantía. |
| 16 al 17/11/2026 | REC-0007 y REC-0008 | Cero hallazgos; los problemas no comparten fenómeno concreto. | Resultado apropiado; no forzó agrupación por categoría amplia. |

En el conjunto completo: cinco Pendiente, cinco abiertos vencidos y nueve asignaciones de motivos. En el subconjunto: dos Pendiente, dos abiertos vencidos y tres asignaciones. Los datos y cobertura compartidos fueron coherentes. Las dos consultas se completaron según lo compartido por el estudiante. No inferir estabilidad entre ejecuciones de estos dos resultados.

## Ajuste posterior, pendiente de comprobación real

analisis-v4: fidelidad a canal/hechos, preguntas relacionadas con el caso, eliminación de evidencia duplicada y atención a datos ya disponibles y riesgos.

respuesta-v6 y politicas-v5: revisar el relato original por encima del resumen sugerido, trato directo y atribución, seguridad antes de evidencia, operaciones solo si están autorizadas, sin condicionar revisión a fotos ni repetir siguientes pasos.

recurrencias-v4: conservar agrupación observada y precisar recomendaciones como comprobaciones usando datos ya disponibles, sin garantías absolutas.

No se cambia modelo, parámetros, esquemas ni estados. La mejora busca reducir los problemas observados, no garantizar salidas perfectas. Los originales anteriores permanecen guardados. Una nueva verificación sería posterior al ajuste y se registraría aparte; no reemplaza estas doce salidas. Conviene priorizar una comprobación puntual de seguridad cuando haya cuota, sin exigir repetir toda la tanda.
