# Comprobación funcional con cinco reclamos

Son casos sintéticos para probar el prototipo. No se modifican los prompts ni se garantiza el resultado. No se presentan como evaluación de precisión general ni como los veinte casos inicialmente propuestos.

## Cargar los datos

En Importar CSV, seleccionar examples/prueba_ia_5_casos.csv, revisar las cinco filas y confirmar. Buscar cada caso por VALIDACION-IA-01 a VALIDACION-IA-05 y anotar el REC que le asignó el sistema: esos códigos dependen de los registros existentes. La importación no consulta a Groq. No importar control_prueba_ia_5_casos.json: contiene los criterios de comparación, no datos para el asistente.

Las recepciones son del 16 al 20 de noviembre de 2026. Se eligieron para poder filtrar esta prueba aparte de los seis casos previos, recibidos en diciembre. No cambiar ni vaciar los datos existentes. Si el periodo ya tiene otros casos, verificar cuáles son antes de analizar. Una reimportación del mismo archivo debe omitir estos cinco identificadores sin duplicarlos.

Los cinco casos entran Pendiente y, al realizar la prueba después de noviembre, tienen su plazo vencido. Es esperado por sus fechas históricas; el servicio puede registrar nuevas alertas. No modifica las capturas de reportes anteriores. En Inicio, al filtrar del 16/11/2026 al 20/11/2026, deben aparecer cinco pendientes, cero resueltos, cinco abiertos vencidos, 0 % resueltos y promedio Sin datos. Las frecuencias de motivos solo aparecen al confirmarlos durante la revisión.

## Análisis y borrador: hasta diez consultas

Para cada uno de los cinco casos:

1. Abrir Asistencia con IA y pulsar Analizar reclamo con IA una sola vez.
2. Conservar y evaluar su salida original antes de corregir motivos: correspondencia del resumen, motivos completos y preguntas pertinentes. Comparar con el archivo de control, que no se envía al análisis.
3. Confirmar los motivos revisados, usando el flujo normal de la aplicación.
4. Generar una respuesta sugerida una sola vez. Antes de editar, comprobar claridad, todos los problemas relevantes, respeto a políticas/seguridad y ausencia de hechos o compromisos inventados. Los borradores son asistidos por la clasificación humana confirmada; no describirlos como un flujo autónomo sin supervisión.
5. Anotar acierto, error o consulta no completada; registrar también si el borrador quedó sin probar porque falló el análisis. No seleccionar solo reintentos favorables. No resolver ni agregar gestiones inventadas para mejorar una salida.

Cobertura: producto incorrecto, daño físico, pedido incompleto, cobros y reembolsos, entrega y retrasos, funcionamiento y atención/seguimiento. También hay negaciones, varios motivos, datos ya aportados y un incidente de seguridad. No se cubre Otro/información insuficiente ni todas las posibles situaciones con solo cinco casos; no afirmar cobertura exhaustiva.

## Recurrencias: dos consultas

1. Periodo 16/11/2026 a 20/11/2026: verificar cinco casos. Analizar una vez. Se esperan dos coincidencias observables: color pedido/recibido distinto (01 y 03) y soporte de cámara con grieta (02 y 04). Comprobar los códigos REC correspondientes, no citar los identificadores de origen como si fueran códigos REC. Otros problemas aparecen una sola vez y no deben forzarse como patrón. Las recomendaciones no deben atribuir causas ni garantizar acciones.
2. Periodo 16/11/2026 a 17/11/2026: verificar dos casos (01 y 02). Analizar una vez. No comparten un problema concreto; devolver cero hallazgos es apropiado. No deben agruparse bajo producto con problemas o calidad.

El asistente puede equivocarse. Evaluar cada respuesta original y guardar Respaldado o Requiere corrección según el contenido. Los motivos esperados son una referencia humana y no se agregan al prompt de recurrencias. Una fecha y un registro distintos no prueban causas comunes ni clientes reales.

## Límite acordado

Máximo previsto sin reintentos: cinco análisis, cinco borradores y dos recurrencias, doce consultas. Si aparece un límite de uso, detener la tanda y continuar luego con los pendientes; no volver a ejecutar las tareas ya evaluadas. No hay una herramienta automática nueva ni llamadas al importar, cambiar filtros o abrir pantallas.

La muestra se redujo por tiempo y cuota de API antes de ejecutar esta comprobación. Registrar resultados por caso y recuentos sobre cinco, sin presentar las antiguas metas 16/20 y 18/20 como si se hubieran medido. Conservar resultados originales, limitaciones y tareas sin probar.
