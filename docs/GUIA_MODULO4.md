# Módulo 4 — alertas y reportes automáticos

Esta guía es temporal para el desarrollo. Al finalizar se consolidarán las instrucciones de uso en un solo README dirigido al usuario.

## Aplicar la actualización

Con Docker Desktop iniciado, ejecutar en PowerShell:

```powershell
cd "C:\Users\USER\Desktop\Proyecto_Reclamos_Tramo1\proyecto_reclamos"
Expand-Archive -LiteralPath "C:\Users\USER\Documents\Codex\2026-12-04\new-chat-4\outputs\Nexo_Accesorios_Modulo4.zip" -DestinationPath . -Force
docker compose up --build -d
docker compose ps
```

Deben aparecer app y worker iniciados. Actualizar localhost:8501. Se conserva el nombre del proyecto y el volumen reclamos_data. La migración agrega tablas y configuración, sin borrar reclamos, originales de IA ni revisiones. No se necesita cambiar la clave.

## Qué hace cada servicio

- app: interfaz. Consultar pantallas no ejecuta las tareas programadas ni llama automáticamente a Groq.
- worker: proceso independiente que revisa los vencimientos cada 60 segundos por defecto y prepara un reporte diario a las 09:00 de Lima. Sigue trabajando con el navegador cerrado mientras esté iniciado. No usa la clave ni realiza consultas de IA.
- Si Docker o el worker están detenidos no se ejecutan tareas. Tras reiniciar se revisan los vencimientos actuales; si ya pasó la hora diaria, se genera el reporte de ayer que falte. No se reconstruyen automáticamente todos los días omitidos mientras estuvo apagado.

La base usa transacciones cortas, tiempo de espera y WAL. El primer cambio de modo de SQLite contempla el arranque simultáneo de ambos servicios. Una concesión de 30 segundos evita que dos procesos worker lideren a la vez; solo uno ejecuta la programación.

## Alertas y automatización

Tres pestañas: Alertas, Servicio y configuración y Ejecuciones.

- Una alerta se crea al alcanzar el límite de un reclamo Pendiente o En atención. No se duplica por repetir la revisión del mismo plazo.
- Resolver finaliza la alerta sin borrarla. Una reapertura conserva la alerta anterior y calcula un nuevo plazo; puede originar otra alerta cuando venza.
- Revisar vencimientos ahora permite comprobar la regla manualmente. En Ejecuciones aparecerá origen Manual; el worker deja origen Automático.
- Actualizar panel consulta el estado y los registros recientes. No es necesario mantener esa página abierta para que funcione el worker.
- El servicio informa su última señal y próximas ejecuciones. Si no hay señal por más de 30 segundos, se muestra Sin señal reciente. Las próximas fechas mostradas no son garantía de ejecución cuando el servicio está detenido.
- Ejecuciones muestra las últimas 100 tareas, con inicio, fin, resultado y conteos. Un fallo revierte los cambios de la tarea y registra Error cuando SQLite permite escribir. Un proceso reiniciado identifica ejecuciones automáticas interrumpidas.

Configuración inicial: plazo de 48 horas, revisión cada 60 segundos, reporte a las 09:00 de Lima. El plazo admite 1–720 horas; la revisión, 5–3600 segundos. Un cambio de plazo solo afecta nuevos registros, nuevas filas importadas y reaperturas. Los límites existentes no se recalculan. Son metas internas, no plazos legales.

## Reportes

Cada reporte corresponde a los reclamos recibidos el día anterior entre 00:00 inclusive y 00:00 del día siguiente exclusivo, en Lima. Contiene:

- Total recibido y estados de esos casos al generar la captura.
- Vencidos de ese periodo.
- Abiertos vencidos de todos los días, separados del total del periodo, para no ocultar pendientes antiguos.
- Identificadores de respaldo, hora de generación y origen Manual o Automático.

La captura se conserva aunque después cambien los reclamos. Solo se guarda un reporte por día de recepción; el botón Generar reporte de ayer reutiliza el existente. Un reporte vacío es válido. Se puede descargar en JSON.

Si se genera manualmente antes de la hora programada, no se generará otra versión automática del mismo día. La fecha de recepción del periodo no equivale a la fecha de generación. En este módulo los conteos se calculan por código; el análisis de recurrencias con IA corresponde al módulo 5.

## Prueba manual sugerida

1. Abrir Alertas y automatización y comprobar el estado En ejecución. Usar Actualizar panel para ver avanzar la señal y las ejecuciones.
2. Conservar el plazo por defecto de 48 horas para esta prueba. Importar examples/prueba_vencimientos.csv: tiene dos casos antiguos y uno con recepción al importar. No se cargan automáticamente al instalar.
3. Esperar hasta una revisión o pulsar Revisar vencimientos ahora. Deben aparecer las dos alertas antiguas, sin duplicarse al repetir.
4. En Consultar reclamos, iniciar y resolver uno de esos casos con una observación real de prueba. Su alerta debe pasar a finalizada y seguir disponible al incluir finalizadas.
5. Reabrir ese caso con justificación. El nuevo límite debe ser futuro y no debe reutilizar la alerta anterior como activa.
6. Abrir Reportes y consultar el reporte existente o generar el de ayer. Los casos antiguos del CSV pueden no pertenecer a ayer: eso permite comprobar la diferencia entre recepción del periodo y vencidos globales.
7. Para comprobar que el worker es independiente, cerrar el navegador durante algo más que el intervalo configurado, abrirlo de nuevo y revisar Ejecuciones.
8. Reiniciar los servicios y comprobar persistencia. Guardar el código y verificar el pipeline de GitHub antes de dar por confirmado Docker/CI de esta actualización.

Para comprobar el aviso de servicio detenido se puede ejecutar docker compose stop worker, esperar más de 30 segundos y actualizar el panel. Se vuelve a iniciar con docker compose start worker. No se borran datos con esas acciones.

## Ajustes pequeños incluidos

- Las etiquetas muestran «Instrucciones de análisis · versión 3» e «Instrucciones de respuesta · versión 5», con explicación de que no cuentan los análisis realizados. Los identificadores internos y los prompts no cambian.
- El formulario de registro muestra el plazo configurado, en lugar de fijar el texto a 48 horas.
- README y resumen de avance actualizados. Las guías siguen siendo de desarrollo hasta la entrega final.

## Verificación y límites

62 pruebas locales satisfactorias, incluida ejecución real del proceso Python sin página abierta, dos revisiones consecutivas, deduplicación, límites de Lima, configuración, arranque simultáneo y recorridos de interfaz AppTest. Evidencia: RESULTADO_PRUEBAS_MODULO4.txt.

No se pudo ejecutar Docker desde la terminal del asistente en esta sesión. Se preparó el workflow para verificar app y worker compartiendo un volumen temporal en CI; su ejecución remota está pendiente. La observación visual final queda pendiente del estudiante. No se hicieron llamadas reales a Groq ni se leyó la clave.

Las tablas configuracion y servicio_automatico contienen valores operativos necesarios y el worker genera registros de ejecución al iniciarse. Al preparar el video se dejarán vacíos los datos de reclamos y sus dependencias conservando la configuración de arranque y explicando esta diferencia antes del reinicio de demostración. No se vacía ninguna tabla durante este módulo.
