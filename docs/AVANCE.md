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

## Tramo 3
- El estudiante confirmó que aplicó los textos simplificados y guardó el módulo 2 en GitHub (commit base b73f570). Pipeline remoto de ese commit: no inspeccionado.
- Groq mediante API REST: análisis, revisión de motivos, borrador y edición revisada. Solo hay consultas bajo acción explícita.
- Prompts y políticas versionados, esquema JSON estricto, validación local y errores controlados sin mostrar claves.
- .env local ignorado por Git y Docker; .env.example vacío. Compose monta .env como secreto de solo lectura. No se creó ni leyó una clave real.
- Entradas, originales, modelo, versión, fecha, duración y consumo guardados en tablas independientes. Las correcciones humanas no reemplazan los originales.
- No se envían respuestas ni se cambian estados por usar IA. Una generación basada en un estado que cambió durante la consulta se rechaza.
- 34 pruebas locales controladas superadas, incluidos cinco recorridos AppTest. Son pruebas de integración, no mediciones de precisión del modelo real.
- Pendientes: aplicación al Escritorio, clave local, consulta real, reconstrucción Docker, pipeline y evaluación de 20 casos. Guía: GUIA_MODULO3.md.
- Próximos tramos: automatización de alertas/reportes, indicadores y recurrencias.

### Ajuste de IA tras la primera prueba real
- El estudiante compartió REC-0002 (mouse con cable en lugar del inalámbrico). Se confirmó la conexión real, clasificación correcta, edición humana y conservación del original.
- Problemas semánticos de la salida v1: pidió número de pedido existente, confundió estado del reclamo con pedido y presentó el relato como comprobado.
- Prompts y políticas v2; contexto con datos ya disponibles, estado_del_reclamo y clasificación revisada. No se borran los originales de v1.
- Se agrega rechazo de solicitudes comunes del número/código de pedido ya registrado y exigencia de nuevo análisis antes de redactar con una versión antigua.
- 38 pruebas locales satisfactorias. Evidencia: RESULTADO_PRUEBAS_IA_V2.txt. La prueba real de v2 sigue pendiente y REC-0002 se considera caso de desarrollo, no parte de los 20 reservados.

### Ajuste de compromisos en el borrador
- Segunda prueba de REC-0002 compartida por el estudiante: resumen y motivo correctos; el borrador aún ofrecía coordinar una entrega o alternativas sin autorización documentada.
- respuesta-v3 y politicas-v3 refuerzan los compromisos condicionales e incluyen un ejemplo concreto. Se conserva analisis-v2 y los originales previos.
- «canvascanvas» fue un efecto de copiar el contenido; el aviso de revisión correspondía a un borrador guardado. No se modifican esas funciones.
- Reorganización propuesta, todavía no aplicada: pestañas Datos del reclamo, Asistencia con IA y Seguimiento e historial, manteniendo búsqueda y selección arriba.
- Prueba real del nuevo prompt pendiente; las pruebas locales usan respuestas controladas.
- Verificación de esta actualización: las 38 pruebas locales existentes pasaron; incluyen persistencia de originales y revisiones, contexto de IA y recorridos de interfaz. No se consultó Groq.

### Cierre de implementación del módulo 3: interfaz y redacción
- Detalle dividido en Datos del reclamo, Asistencia con IA y Seguimiento e historial. Búsqueda, filtros y selección se mantienen arriba. Datos incorpora referencia del cliente, pedido y producto.
- respuesta-v4 evita dar por comprobado el error, anticipar la coordinación de una solución y repetir el siguiente paso. Se mantienen analisis-v2 y politicas-v3.
- Prueba real de v3 compartida por el estudiante: ya no ofrecía una operación concreta sin autorización; se ajustó neutralidad y repetición para v4.
- 38 pruebas locales satisfactorias, con comprobaciones de distribución por pestañas, generación y edición, conservación del original y transiciones de estado. Evidencia: RESULTADO_PRUEBAS_CIERRE_MODULO3.txt.
- Paquete de actualización para extraer en la carpeta del Escritorio: Nexo_Accesorios_Modulo3_Cierre.zip. La sesión no tiene permiso de escritura directa en el Escritorio; no se afirma que allí se haya aplicado.
- Implementación de estos ajustes terminada. Pendientes: revisión visual del estudiante, prueba real de respuesta-v4, reconstrucción Docker y pipeline del cambio. La evaluación final con 20 casos reservados sigue pendiente.

### Corrección de selección de pestañas
- El estudiante reportó un salto temporal o permanente a Datos del reclamo al analizar con IA.
- Las pestañas ahora usan una clave por reclamo y on_change="rerun", para registrar la selección y enviarla de nuevo en cada recarga. La clave no depende de la versión del caso, por lo que tampoco cambia al guardar seguimiento.
- 39 pruebas locales satisfactorias. Se comprueba tanto el estado de sesión como el índice activo enviado a la interfaz, después de análisis, confirmación de motivos, generación, validación, guardado de revisión, consulta del original y cambios de estado. Las tres pestañas mantienen su selección en recargas sucesivas.
- Pruebas controladas sin API real. El acceso visual al navegador no estuvo disponible en esta sesión; no se afirma haber observado o descartado fotogramas transitorios en el navegador.
- Actualización: Nexo_Accesorios_Modulo3_Pestanas.zip. Aplicación al Escritorio y reconstrucción Docker pendientes del estudiante.

### Investigación del rechazo de Groq en REC-0003
- Comparados los ZIP originales, Ajuste1, Cierre, Pestañas y los archivos del Escritorio. Antes de esta corrección, ai_client.py coincide con Ajuste1 (SHA256 abreviado a0c1c8a74d41); ai_service.py también coincide (c4793cfd31ad). La actualización de pestañas no modificó el payload ni el prompt de análisis. El Escritorio coincide con la copia de trabajo previa a este diagnóstico.
- Hallazgo confirmado: el manejador ocultaba el estado HTTP y el código de rechazo tras un único mensaje genérico para múltiples errores. La causa del rechazo real en REC-0003 todavía no está identificada porque ese dato no se conservaba.
- Se distingue formato/esquema, modelo, autenticación, permisos, límites y servidor. Solo se muestran HTTP y códigos/parámetros de una lista cerrada; no mensajes libres, claves ni failed_generation.
- La interfaz etiqueta el análisis anterior cuando falla la nueva consulta y muestra su versión. Un análisis antiguo sigue requiriendo actualización antes de redactar; no se borra ni se modifica su original.
- No se cambia la solicitud que ya funcionaba, el modelo ni los prompts sin evidencia del rechazo. No se agregan reintentos ni llamadas automáticas.
- 43 pruebas locales controladas satisfactorias, incluyendo HTTP 400, conservación del análisis previo y pestaña activa. No equivalen a reproducción del fallo real. Docker y acceso a la API configurada por el estudiante no disponibles desde esta sesión; clave no leída.
- Paquete: Nexo_Accesorios_Modulo3_Diagnostico.zip. Pendiente aplicar, reproducir una vez y obtener el nuevo mensaje HTTP para resolver la causa concreta.

### Prompts generales de tienda tecnológica y avisos de acciones
- El estudiante confirmó nueva consulta real satisfactoria tras el diagnóstico y conservación del borrador original y la revisión. El rechazo anterior no se reprodujo; su causa HTTP exacta no se obtuvo.
- analisis-v3, respuesta-v5 y politicas-v4: criterios para todas las categorías, varios motivos, negaciones, datos insuficientes, evidencia pertinente, gestiones previas, límites de autorización y preguntas no repetidas.
- Análisis y borrador comparten hasta cinco gestiones recientes, limitadas a 500 caracteres cada una. No se cambian endpoint, modelo, esquema JSON ni parámetros de generación.
- Confirmaciones en toast de cinco segundos, consumidas una vez tras recarga; errores con toast de seis segundos y explicación junto al formulario. Indicador de IA con tiempo transcurrido. El estado de revisión se muestra como caption.
- 44 pruebas locales satisfactorias. Se verifica emisión, duración y no repetición de avisos, errores, selección de pestañas, datos persistentes y contexto acotado de gestiones.
- Matriz de 16 casos de desarrollo documentada; no son resultados del modelo ni sustituyen los 20 casos reservados. Pruebas reales de versiones nuevas, observación visual del navegador y pipeline pendientes.
- Aplicación mediante Nexo_Accesorios_Modulo3_Prompts_Avisos.zip en el Escritorio y reconstrucción Docker a cargo del estudiante.

## Tramo 4 — automatización de vencimientos y reportes
- Proceso worker independiente de Streamlit, iniciado por Compose con el mismo volumen reclamos_data; no necesita ni recibe el secreto de Groq.
- Plazo configurable (48 horas por defecto) para nuevos registros/importaciones y reaperturas; se mantienen los límites existentes. Revisión configurable (60 segundos por defecto) y reporte diario (09:00 de Lima por defecto).
- Alertas únicas por reclamo y plazo, exclusión de resueltos, finalización sin borrar y nuevo ciclo tras reapertura. Las alertas no modifican estados del reclamo.
- Reportes persistentes de recepción del día anterior con estados al generar; vencidos de ese periodo y vencidos globales separados, con códigos de respaldo. Capturas únicas por día, sin recalcular las ya guardadas. Recuperación al iniciar del reporte de ayer si pasó su hora; sin reconstrucción de todos los días apagados.
- Latido, concesión para un solo proceso líder, estado desactualizado tras 30 segundos, registro de ejecuciones con origen y control de tareas interrumpidas. Botones manuales diferenciados del origen Automático.
- Pantallas Alertas y automatización (tres pestañas) y Reportes. Consulta de pantallas sin ejecutar tareas; botones de actualización explícita. Descarga del reporte en JSON.
- Etiquetas de IA aclaradas como versiones de instrucciones; no cambian prompts ni versiones internas. Texto del plazo de registro dinámico.
- Se detectó y corrigió un bloqueo de SQLite en el primer arranque simultáneo al activar WAL. 62 pruebas locales satisfactorias, incluyendo proceso real Python sin interfaz abierta; evidencia en RESULTADO_PRUEBAS_MODULO4.txt.
- El código del workflow incorpora verificación de app y worker con volumen temporal compartido. Docker desde la terminal del asistente, pipeline remoto y revisión visual final: pendientes. No se leyó una clave ni se llamó a Groq.
- Paquete Nexo_Accesorios_Modulo4.zip preparado para actualizar el Escritorio con Expand-Archive. Todavía no aplicado allí por el asistente. Guía temporal: GUIA_MODULO4.md.
- Próximo tramo: indicadores y recurrencias. Evaluación final de IA con 20 casos reservados y entregables continúan pendientes.

## Confirmación del módulo 4 por el estudiante
- Se confirmó servicio activo, revisiones automáticas/manuales sin alertas duplicadas, finalización al resolver, reporte histórico consistente con JSON, ausencia de duplicación, ejecución sin navegador y persistencia tras reinicio. El estudiante indicó que los Actions de los cuatro módulos fueron satisfactorios.
- Se acordó mantener JSON y agregar Excel en el módulo 5, con gráficos e indicadores. No modificar capturas históricas para mostrar el estado actual. Mantener UTC en JSON y explicitar Lima en la presentación.

## Tramo 5 - indicadores, recurrencias y Excel
- Nueva pantalla inicial con filtros inclusivos por recepción en Lima, total, estados, vencidos abiertos del periodo, porcentaje resueltos/total y promedio desde recepción al cierre vigente de casos actualmente resueltos. Reaperturas excluidas del promedio hasta resolver otra vez; sin casos se muestra Sin datos.
- Gráficos por estado, motivos confirmados, producto y día de recepción. Solo cuenta la última revisión humana de motivos disponible por caso, incluso si existe un nuevo análisis aún sin confirmar. Se informa cobertura y multietiqueta. Lectura consistente de SQLite; no se calculan cifras con IA.
- Reportes separados en pestañas persistentes Reportes diarios y Recurrencias con IA. El gráfico histórico y las descargas JSON/XLSX usan la captura guardada; el JSON mantiene campos y fechas UTC. XLSX muestra Lima y cuatro hojas: Resumen, Estados, Reclamos del periodo y Vencidos globales. No se agrega una dependencia de ofimática.
- recurrencias-v1: hasta 24 casos recientes por orden de registro, descripciones hasta 700 caracteres, conteos del periodo completo y cobertura explícita. Cero a tres hallazgos, cada uno con al menos dos códigos distintos pertenecientes a la muestra. Se valida estructura e IDs; el encargado contrasta el contenido, con decisión y observación separadas del original. No se ejecutan recomendaciones.
- Tabla recurrencias_ia: entradas/salidas originales, modelo, instrucciones, captura, tiempo, tokens y última revisión de cada análisis. Nuevas generaciones agregan registros; la pantalla muestra el último del mismo periodo. Fallos conservan el anterior. Se rechazan resultados si los datos cambian durante la consulta y se avisa si cambian después.
- 77 pruebas locales satisfactorias: 62 anteriores y 15 nuevas. Incluyen indicadores exactos, fechas Lima, motivos revisados, reapertura, muestra acotada, ausencia de identificadores estructurados de cliente/pedido, esquema estricto, IDs inválidos, concurrencia, originales, revisiones, navegación, fallos de API y estructura/valores del XLSX. Evidencia: RESULTADO_PRUEBAS_MODULO5.txt. No se usó una clave real ni se llamó a Groq.
- Paquete Nexo_Accesorios_Modulo5.zip preparado para aplicar con Expand-Archive; no se escribió sobre el proyecto del Escritorio. La suite local no sustituye revisión visual, apertura en Excel/LibreOffice, Docker, consulta real de recurrencias ni el nuevo Actions; pendientes del estudiante.
- Próximo tramo tras la comprobación manual: integración y diseño final, evaluación de IA reservada, capturas/evidencias e informe, video y presentación según la rúbrica. No se vació ninguna base ni se consolidaron aún las guías de desarrollo en el README final de usuario.

## Decisiones

### Ayudas de revisión para los distintos motivos
- El estudiante confirmó el aviso de posible riesgo y pidió ampliar el aporte a otros reclamos. Se añadió un apartado opcional Guía para revisar esta respuesta, con orientación general y ayudas para los ocho motivos definidos en el sistema.
- La selección usa exclusivamente la clasificación humana guardada en el contexto original del borrador. Si los motivos cambian después, se conserva la guía correspondiente a esa respuesta y el aviso existente de clasificación anterior. No se confunden sugerencias no confirmadas con decisiones humanas.
- Incluye entregas, funcionamiento, daño físico, variante incorrecta, faltantes, cobros/reembolsos, atención y descripción insuficiente. Orienta pertinencia de datos, límites de autorización, fidelidad al relato y prudencia técnica. Mantiene el aviso específico ante posibles riesgos.
- Son ayudas para el encargado, no conclusiones sobre el caso ni comprobación semántica de corrección. Apartado cerrado inicialmente para evitar saturar la pantalla. No se cambia el prompt, no se agrega una casilla, no se reescribe o envía la respuesta ni se alteran estados o datos.
- 81 pruebas locales controladas satisfactorias; nueva comprobación de selección multimotivo, ausencia de ayudas ajenas, vínculo con el contexto de la respuesta tras cambiar motivos y conservación del original sin consultas adicionales. Evidencia RESULTADO_PRUEBAS_GUIAS_REVISION.txt. Revisión visual en instalación del estudiante pendiente.
- Paquete Nexo_Accesorios_Modulo6_GuiasRevision.zip. Abrir un borrador guardado permite comprobarlo sin consumir API. Esta mejora no amplía el alcance hacia otros procesos ni sustituye el recorrido integrado final y Actions pendientes.

### Aviso de revisión ante posible riesgo
- Comprobación real posterior al ajuste: REC-0011 con analisis-v4 tuvo resumen fiel, motivos correctos y ninguna pregunta adicional. El borrador respuesta-v6 volvió a preguntar si seguía suspendido y solicitó una foto, sin incluir toda la orientación de seguridad. No se considera satisfactorio por completo ni se reemplaza la evidencia previa con su corrección manual.
- El estudiante autorizó una prioridad final de redacción y un control específico. respuesta-v7 enfatiza orientación directa, sin volver a preguntar por suspensión ya informada ni sustituir revisión autorizada por fotografía o coordinación genérica.
- Aviso en la respuesta sugerida cuando la descripción menciona posibles chispas, humo, hinchazón, sobrecalentamiento, quemaduras, olor a quemado o descarga eléctrica. Es una ayuda conservadora por menciones, no diagnóstico ni validación semántica de seguridad: puede aparecer ante negaciones y no cubre todo peligro posible.
- El aviso recuerda revisar suspensión de uso, no reconexión/reparación, atención autorizada y no condicionar la orientación a fotos. No se agrega una casilla obligatoria, no se cambia el contrato de guardado, no se inserta texto automáticamente y no se bloquea el guardado por patrones de palabras. El encargado conserva la revisión y edición mediante la confirmación existente.
- 80 pruebas locales controladas satisfactorias, incluida edición con aviso, conservación del original, guardado y estado sin cambios y sin consultas adicionales. Evidencia RESULTADO_PRUEBAS_AVISO_SEGURIDAD.txt. No se ejecutó API real, evaluación ampliada, revisión integral, reinicio Docker ni limpieza de datos durante este ajuste.
- Paquete Nexo_Accesorios_Modulo6_AvisoSeguridad.zip. Pendientes de desarrollo: aplicar/revisar el aviso, comprobación real puntual de respuesta-v7 si hay cuota, recorrido integrado final, persistencia tras reinicio y Actions de la última actualización. Diseño aceptado por el estudiante; no hacen falta módulos funcionales nuevos dentro del alcance acordado. Documentación final, video y preparación de base vacía se reservan para el final.

### Ajuste conjunto después de las doce consultas reales
- El estudiante completó y compartió cinco análisis, cinco borradores y dos recurrencias con las versiones fijadas. Motivos exactos en 5/5; otras observaciones de análisis (redundancia/pertinencia y canal inventado) y cinco borradores con alguna corrección. Las recurrencias identificaron los dos patrones previstos en cinco casos y ninguno en el subconjunto de dos casos sin coincidencias. No inferir precisión general de esta comprobación pequeña.
- Registro de desarrollo en RESULTADOS_PRUEBA_IA_5_CASOS.md. Esas salidas pertenecen a analisis-v3/respuesta-v5/politicas-v4/recurrencias-v3 y no prueban las versiones nuevas. El archivo de control de la tanda conserva sus versiones originales. No se inventan métricas de tiempo o tokens no verificadas ni revisiones guardadas no confirmadas por el estudiante.
- Ajuste autorizado: analisis-v4, respuesta-v6, politicas-v5 y recurrencias-v4. Prioridades de seguridad, fidelidad al relato, autorización y pertinencia; consolidación de evidencia, datos disponibles, trato directo y siguiente paso sin repeticiones. Se conserva la clasificación y agrupación de recurrencias; recomendaciones preventivas como comprobaciones.
- No se cambia la integración HTTP, el modelo, parámetros, esquemas, cálculos ni estados. No se agrega rechazo semántico por palabras clave que pueda confundir instrucciones preventivas con propuestas peligrosas. Las reglas de formato/IDs siguen controladas por código y el contenido por revisión humana.
- Suite completa controlada de 79 pruebas; resultado en RESULTADO_PRUEBAS_AJUSTE_FINAL_IA.txt. No mide eficacia semántica del ajuste ni consume la API. Paquete Nexo_Accesorios_Modulo6_AjusteFinalIA.zip para aplicar en el Escritorio; consulta real puntual posterior, revisión final de integración y nuevo Actions pendientes. No se vaciaron datos ni se preparó documentación académica final/video.

### Comprobación real reducida a cinco casos
- El estudiante aceptó el diseño claro y acordó reducir la prueba por tiempo y cuota de API: cinco reclamos importados por CSV, cinco análisis, hasta cinco borradores y dos consultas de recurrencias (con/sin coincidencias). Se sustituye el plan de veinte casos para esta comprobación; no presentar las metas 16/20 y 18/20 como medidas realizadas ni inferir precisión general de cinco casos.
- Se prepararon examples/prueba_ia_5_casos.csv, control_prueba_ia_5_casos.json y GUIA_PRUEBA_IA_5_CASOS.md. Cinco descripciones sintéticas nuevas con criterios previos, siete categorías, multimotivo, negaciones, datos aportados y seguridad. No se cubren todas las reglas ni Otro/información insuficiente. No se retocan prompts para garantizar aciertos.
- Recepción entre 16 y 20 de noviembre: se separan de los seis casos previos de diciembre. Conjunto completo: coincidencias de color diferente entre 01/03 y soporte agrietado entre 02/04; 05 es distinto. Subperiodo 16-17 de noviembre incluye 01/02, sin problema concreto compartido. Usar los códigos REC que se asignen, sin fijar el número secuencial.
- Se comprobó con el importador y métricas reales en SQLite temporal: cinco filas válidas, cinco creados y cinco omitidos al reimportar; filtros de cinco/dos, cinco pendientes/vencidos y promedio Sin datos. Ninguna consulta a Groq ni escritura sobre los datos del estudiante. Los resultados esperados no se envían como respuestas correctas en el análisis ni en recurrencias.
- Paquete Nexo_Accesorios_PruebaIA_5Casos.zip con ejemplos y esta nota temporal. No cambia código ni exige reconstrucción Docker. Carga en la aplicación y doce consultas como máximo previsto sin reintentos pendientes. Evaluar la primera salida, registrar errores/omitidos y continuar con pendientes si se alcanza la cuota.

### Diseño claro y navegación del tramo 6
- A petición del estudiante, apariencia pensada para modo claro: tema nativo azul, fondo suave, contraste de texto, bordes consistentes, encabezado comercial y menú lateral agrupado en una tarjeta. Indicadores con bordes y filtros de consulta en dos filas para dar espacio a las fechas. Se conserva la navegación existente y sus etiquetas.
- Configuración .streamlit/config.toml incluida expresamente por Dockerfile. No se agregan dependencias ni estilos CSS que sustituyan controles nativos. El usuario puede seleccionar Light en el menú de Streamlit si su navegador conserva System o Dark.
- Se retiraron referencias repetidas a Lima de etiquetas y títulos de las pantallas; se conserva la conversión de fechas, UTC en el JSON y las etiquetas de zona horaria del Excel para que el archivo sea interpretable fuera de la aplicación. La ayuda del formato CSV mantiene su ejemplo con desplazamiento horario por ser necesario para preparar el archivo.
- Verificación visual mediante navegador en localhost:8502, con base de prueba separada y sin clave de IA. Se inspeccionaron tema Light, menú, indicadores, registro y consulta. No se tocó la base activa del usuario ni su localhost:8501. Servidor de comprobación detenido al terminar.
- Suite completa: 79 pruebas satisfactorias; evidencia RESULTADO_PRUEBAS_DISENO_MODULO6.txt. Docker no reconstruido por el asistente; aplicación del paquete y revisión en instalación del estudiante pendientes. No se modifica el comportamiento de la IA ni se evalúan sus resultados con estas pruebas.
- Paquete acumulativo de interfaz Nexo_Accesorios_Modulo6_DisenoClaro.zip: incluye simplificación de mensajes de la revisión anterior y el diseño claro. No es el cierre del tramo 6 ni la documentación final.
- Evaluación real prevista: 20 casos nuevos etiquetados antes de consultar, sin reutilizar los casos de ajuste; primera salida original evaluada antes de correcciones, motivos como conjuntos y calidad de borrador con criterios acordados. Conservar fallos y reintentos por separado, sin escoger solo resultados favorables. Las recurrencias se evalúan en conjuntos aparte. No se ha iniciado esta evaluación ni creado resultados ficticios.

### Primera revisión de interfaz del tramo 6
- El estudiante confirmó las cuatro hojas de Excel, persistencia de la revisión de recurrencias, botón deshabilitado para periodo vacío y validación de fechas invertidas. Informó commit y push; se observó el commit local 239e3ca y carpeta del Escritorio limpia. El Actions de ese push no se verificó en esta sesión.
- Con recurrencias-v3 se compartieron dos respuestas distintas para los mismos seis casos: una sin hallazgos y otra con el patrón de audio, pero recomendando controladores/puerto/cable sin contexto suficiente. Se conservan como limitaciones reales de desarrollo. El estudiante guardó Requiere corrección y confirmó su persistencia. No se cambia el prompt otra vez en esta revisión.
- Según indicación del estudiante, la documentación final y el video se elaborarán al final con sus instrucciones específicas. Esta nota solo registra continuidad técnica. El borrador sigue siendo referencia del enfoque, no un entregable final terminado.
- Simplificación de textos en indicadores, reportes, recurrencias, importación y seguimiento. Se retira la explicación UTC/JSON/Excel de la pantalla de descargas; se conserva el comportamiento de ambos formatos. Selector de día del reporte presentado dd/mm/aaaa, manteniendo el valor interno.
- Errores HTTP de IA con mensaje breve y diagnóstico seguro en Detalles para soporte. HTTP 429 indica límite de uso; un fallo en recurrencias identifica expresamente el resultado anterior. Versiones de instrucciones individuales quedan en apartados opcionales. El histórico de tareas presenta resúmenes legibles en lugar de JSON; el almacenamiento original no cambia.
- Se conserva información necesaria: fechas Lima, carácter histórico del reporte, alcance de muestra, aviso de descripción parcial cuando realmente existe, revisión humana y ausencia de aplicación automática de recomendaciones. No se modifican cálculos, estados, datos, modelos, prompts ni estructura de exportación.
- 79 pruebas locales satisfactorias; nueva comprobación de HTTP 429 desde transporte controlado hasta interfaz, conservación de originales, diagnóstico seguro, pestaña activa y ausencia de reintentos. Evidencia RESULTADO_PRUEBAS_INTERFAZ_MODULO6.txt. No se llamó a Groq real ni se escribió en el proyecto/base del Escritorio.
- Paquete incremental Nexo_Accesorios_Modulo6_Interfaz.zip. Aplicación con Expand-Archive y reconstrucción Docker por el estudiante. Revisión visual posterior a aplicar, pruebas de recurrencias con conjuntos distintos y evaluación final de IA siguen pendientes. El tramo 6 no se considera terminado por este ajuste.

### Criterios generales de recurrencias tras la segunda consulta real
- El estudiante compartió recurrencias-v2: patrón de audio respaldado por REC-0003/REC-0006 y agrupación de faltantes/falla de teclas en REC-0005/REC-0001. La segunda agrupación mezcla fenómenos distintos y recomienda inventario/configuración sin evidencia suficiente. No había guardado Requiere corrección al solicitar el ajuste siguiente.
- recurrencias-v3 define fenómeno concreto compartido; excluye agrupaciones basadas solo en producto/categoría o recomendaciones comunes. Incorpora contrastes de funcionamiento, faltantes, variantes, entrega, daño, cobros, atención y negaciones; contempla multimotivo, información insuficiente, seguridad, estado actual y cobertura. Cada recomendación debe responder al fenómeno sin inventar causas ni garantizar prevención.
- Matriz de 22 contrastes de desarrollo en CRITERIOS_RECURRENCIAS.md, sin resultados atribuidos a Groq ni reutilización como evaluación final reservada. No se introduce lógica semántica por palabras clave ni se fuerza un resultado para los códigos de la muestra.
- La suite mantiene 78 pruebas locales con transportes controlados y verifica aviso/conservación de recurrencias-v2 tras actualizar instrucciones. Evidencia: RESULTADO_PRUEBAS_RECURRENCIAS_V3.txt. Consulta real de v3 y nuevo Actions pendientes. No se desplegó el paquete en el Escritorio, no se llamó a la API real y no se cambió la base del usuario.
- Paquete incremental Nexo_Accesorios_Modulo5_CriteriosRecurrencias.zip; contiene también la interfaz con aviso de actualización y gráficos por fila del ajuste previo.

### Ajuste posterior a la consulta real de recurrencias
- El estudiante comprobó filtros, promedio e indicadores. El resumen de Excel coincidió con JSON; la verificación completa de las otras hojas no fue confirmada expresamente.
- Primera consulta real de recurrencias: seis casos, salida sin hallazgos basada solo en dos motivos confirmados no repetidos; no aprovechó los relatos de audio de REC-0003 y REC-0006. Mencionó recortes inexistentes. Esto es un resultado de desarrollo, no evaluación reservada.
- Se inspeccionó localhost:8501: indicadores 6/1/1, 16.7 % y 100.6 h; estados 4/1/1; fechas de recepción y cierre de REC-0004 consistentes con el promedio; reporte histórico y captura de recurrencias coherentes en conteos. No se modificaron los casos ni se llamó a Groq desde el navegador.
- recurrencias-v2 refuerza comparación de todas las descripciones y límites de cobertura reales. Se muestra aviso al consultar resultados antiguos sin borrarlos. Gráficos de indicadores en filas completas para dar espacio a las etiquetas, tras observar cortes en una ventana estrecha.
- 78 pruebas locales satisfactorias; evidencia RESULTADO_PRUEBAS_RECURRENCIAS_V2.txt. No acreditan precisión semántica del prompt nuevo. Nueva consulta real, revisión visual posterior al ajuste, aplicación y reconstrucción Docker y Actions pendientes. La terminal no pudo ejecutar docker.exe por Acceso denegado; no se consultó por SQL la base activa ni se desplegó en el Escritorio.
- Paquete incremental: Nexo_Accesorios_Modulo5_AjusteRecurrencias.zip. Instrucciones y alcance en AJUSTE_RECURRENCIAS_V2.md.
- Al pausar, el estudiante acordó continuar con módulo 4 y cambiar entonces la etiqueta visible analisis-v3/respuesta-v5 por una explicación entendible de la versión de las instrucciones. Mantener los identificadores internos y el historial de resultados.
- Al final: un único README orientado al usuario en el paquete de código; guías actuales son de desarrollo. Preparar copia de SQLite para capturas y una base con tablas vacías para el video, conservando respaldo previo. No vaciar datos ahora.
- La fecha se almacena en UTC y se presenta en Lima.
- El primer módulo fija 48 horas; se hará configurable con la automatización.
- Se permiten múltiples reclamos para un mismo pedido. La futura importación evitará duplicados por identificador del reclamo.
- No introducir datos o resultados de IA ficticios como si procedieran de la API.
