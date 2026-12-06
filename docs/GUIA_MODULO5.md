# Módulo 5: indicadores, recurrencias y Excel

Guía temporal de desarrollo. Al finalizar el proyecto se consolidará la documentación de uso en un único README; no se borran ahora las guías ni las evidencias.

## Aplicar

En PowerShell, con Docker Desktop iniciado:

```powershell
cd "C:\Users\USER\Desktop\Proyecto_Reclamos_Tramo1\proyecto_reclamos"
Expand-Archive -LiteralPath "C:\Users\USER\Documents\Codex\2026-12-04\new-chat-4\outputs\Nexo_Accesorios_Modulo5.zip" -DestinationPath . -Force
docker compose up --build -d
docker compose ps
```

Actualizar http://localhost:8501. Se mantienen app, worker, nombre del proyecto, volumen y clave existentes. La inicialización agrega recurrencias_ia; no elimina reclamos ni modifica los reportes anteriores. No se agregan paquetes externos: los gráficos usan las dependencias de Streamlit y el XLSX se escribe con la biblioteca estándar de Python.

## 1. Inicio e indicadores

Ahora es la pantalla de entrada. Consultar sin fechas incluye todos los reclamos. Las fechas filtran por recepción en Lima, incluidos ambos extremos.

1. Comparar el total y los estados del gráfico con Consultar reclamos, usando las mismas fechas.
2. Revisar abiertos vencidos: solo Pendiente/En atención del periodo cuyo límite ya se alcanzó. Este indicador difiere de los vencidos globales del reporte diario.
3. Revisar resueltos/total: porcentaje de casos actualmente resueltos entre todos los recibidos en el periodo; no mide cumplimiento del plazo.
4. El promedio usa horas entre recepción y cierre vigente de los casos actualmente resueltos. Una reapertura excluye ese caso hasta su nueva resolución. No se promedian todos sus ciclos de atención.
5. El gráfico de motivos usa la última clasificación confirmada por el encargado de cada caso; no cuenta sugerencias sin revisar. Un nuevo análisis sin confirmar no reemplaza la revisión anterior. Se informa cuántos casos tienen motivos confirmados y cuántos faltan. Un caso puede aportar varios motivos.
6. Probar un periodo sin registros: total cero y promedio/porcentaje Sin datos. Invertir las fechas debe mostrar validación.
7. Consultar los casos incluidos permite contrastar los gráficos. Actualizar indicadores vuelve a leer la base. No es una captura histórica y no se actualiza sola mientras la pantalla permanece abierta.

Los gráficos adicionales muestran producto y recepción por día. Solo aparecen días con registros. Abrir estas pantallas no llama a Groq ni cambia estados.

## 2. Reportes diarios: Excel adicional

1. Abrir Reportes → Reportes diarios y seleccionar una captura existente.
2. Descargar JSON y Descargar también en Excel.
3. Abrir el XLSX en Excel o LibreOffice. Comprobar cuatro hojas: Resumen, Estados, Reclamos del periodo y Vencidos globales.
4. Comparar totales, estados, códigos y vencidos con la pantalla y el JSON.
5. Las fechas JSON siguen en UTC; las del Excel están expresamente identificadas en Lima. Representan los mismos instantes.
6. Cambiar un caso después de generar la captura no modifica sus descargas. El gráfico del reporte también usa los estados históricos.

El Excel contiene lo que la captura conserva: estados agrupados y códigos, no inventa detalles individuales de producto/estado que no se guardaban en el reporte. JSON conserva su estructura y sigue siendo el formato principal. Los archivos vacíos conservan encabezados y conteos cero. La apertura en Excel/LibreOffice debe comprobarla el estudiante; las pruebas locales verifican estructura XML/relaciones del XLSX, valores y texto literal, sin ejecutar una aplicación de ofimática.

## 3. Recurrencias con IA

1. Abrir Reportes → Recurrencias con IA. La pestaña mantiene la selección al analizar y guardar.
2. Elegir fechas de recepción o dejarlas vacías. Usa los datos actuales; es independiente del reporte diario seleccionado.
3. Se necesitan al menos dos reclamos. Usar casos de desarrollo con problemas repetidos y otros distintos; no usar los 20 casos reservados para ajustar instrucciones.
4. Pulsar Analizar recurrencias con IA. Hace una única solicitud explícita y muestra progreso; abrir la página no consume API.
5. Revisar problema, códigos de respaldo, recomendación y limitaciones. Puede devolver cero hallazgos: no se fuerza un patrón.
6. Abrir Casos y conteos utilizados en esta captura. Contrastar cada afirmación con las descripciones enviadas. Un código válido no demuestra que el texto respalde la conclusión.
7. Seleccionar Respaldado o Requiere corrección. En el segundo caso, escribir al menos cinco caracteres de observación. Marcar la casilla de contraste y guardar la revisión. El original permanece intacto.
8. Repetir el análisis genera un nuevo registro. La pantalla muestra el último del mismo periodo; las entradas y salidas anteriores permanecen en SQLite. Se conserva la última revisión de cada resultado, no cada edición de su observación.
9. Si cambia un caso durante la consulta, el resultado se rechaza para evitar guardar datos mezclados. Si cambia después, se informa que el resultado corresponde a su captura anterior. Fallos de API o códigos fuera de la muestra conservan el último resultado guardado.

La muestra incluye hasta 24 casos más recientes por orden de registro, con descripciones de hasta 700 caracteres; los conteos corresponden al periodo completo. La pantalla muestra cobertura y recortes. No es una muestra estadística ni permite atribuir porcentajes de recurrencia a toda la tienda. No se envían automáticamente las referencias de cliente/pedido; los textos libres podrían contener datos introducidos por el operador. No se ejecutan recomendaciones ni se envían mensajes. El worker no consulta IA.

## Comprobación y cierre

Las pruebas automáticas usan bases temporales y respuestas controladas. No consumen la API real ni acreditan precisión del modelo. Evidencia: RESULTADO_PRUEBAS_MODULO5.txt. Después de aplicar se deben comprobar la presentación visual, una consulta real de recurrencias, apertura del XLSX, Docker y el nuevo GitHub Actions.

El estudiante confirmó funcionamiento y Actions de los módulos 1 a 4. Tras comprobar este módulo continúa el tramo 6: integración, diseño visual, evaluación final de IA con 20 casos reservados, evidencias y entregables académicos. Mantener los datos para evidencias; al terminar se preparará una base de reclamos vacía para el video, con respaldo previo. No se vacía ahora.
