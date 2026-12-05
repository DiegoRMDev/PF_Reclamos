# Avance del desarrollo

## Tramo 1
- Guía completa de alcance y trazabilidad conservada en BORRADOR_PROYECTO.md.
- Base de código: registro validado, almacenamiento SQLite, códigos únicos, consulta y búsqueda.
- Primera interfaz de registro y consulta preparada.
- Pruebas de lógica y archivos de Docker/Compose/pipeline preparados.
- Pendientes de implementación: CSV, seguimiento, historial, IA, worker, alertas, indicadores, reportes y evaluación final.
- Verificación local: cinco pruebas de lógica superadas, incluyendo persistencia, 30 registros, entradas inválidas, búsquedas y cálculo del plazo.
- Recorrido de interfaz mediante Streamlit AppTest superado: rechazo de datos vacíos, guardado, búsqueda y consulta tras reiniciar la sesión. Total: seis pruebas satisfactorias. No equivale a inspección visual en navegador.
- Python 3.12 preparado dentro del espacio de trabajo y entorno virtual disponible para esta sesión. No se ha registrado Python como instalación global.
- Al preparar el tramo 1, Docker no estaba disponible para el asistente. Posteriormente el estudiante confirmó ejecución con Docker, pruebas manuales, persistencia y pipeline satisfactorio en GitHub: DiegoRMDev/PF_Reclamos (commit base local e3d1ce5).
- Evidencia automatizada del tramo 1: docs/RESULTADO_PRUEBAS.txt. Pruebas manuales confirmadas por el estudiante; capturas para el informe pendientes.

## Tramo 2
- Nombre incorporado: Nexo Accesorios.
- Comentarios y docstrings breves en funciones principales y configuración Docker/pipeline.
- CSV UTF-8 con coma o punto y coma; máximo 500 filas y 1 MB. Validación completa antes de escribir; vista previa y confirmación.
- Duplicados controlados por origen_id: se omiten IDs ya importados sin reemplazar datos ni reiniciar estados. Se admiten distintos reclamos del mismo pedido.
- Estados: pendiente -> en atención -> resuelto; reapertura hacia en atención con justificación y nuevo plazo interno de 48 horas. Observaciones obligatorias de 5 a 2000 caracteres.
- Historial persistente y actualización transaccional. Control de versión para rechazar escrituras basadas en datos antiguos.
- Filtros por estado y fechas de recepción en Lima.
- Migración incremental desde la base del módulo 1, conservando reclamos, IDs, descripciones y fechas. Casos previos reciben una marca de migración; no se atribuyen acciones históricas inexistentes.
- Veinte pruebas locales satisfactorias con Python 3.12 y Streamlit 1.68. Incluyen tres recorridos de interfaz con AppTest, migración, reapertura, rollback y archivos inválidos. Evidencia: RESULTADO_PRUEBAS_MODULO2.txt.
- El estudiante confirmó instalación de la actualización, ejecución con Docker y pruebas manuales satisfactorias de importación, duplicados, estados, historial, filtros y persistencia. Pipeline remoto del módulo 2: pendiente de confirmar.
- Ajuste posterior: instrucciones de importación y mensajes de duplicados redactados con lenguaje más claro. Preparado en la copia de trabajo; pendiente de copiar al Escritorio y reconstruir la imagen.
- Pendientes funcionales del proyecto: Groq y prompts, alertas y reportes automáticos, indicadores, recurrencias y evaluación final de IA.

## Decisiones
- La fecha se almacena en UTC y se presenta en Lima.
- El primer módulo fija 48 horas; se hará configurable con la automatización.
- Se permiten múltiples reclamos para un mismo pedido. La futura importación evitará duplicados por identificador del reclamo.
- No introducir datos o resultados de IA ficticios como si procedieran de la API.
