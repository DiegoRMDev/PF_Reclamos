# Guía del proyecto — borrador de trabajo

## 1. Título
Diseño e implementación de un sistema automatizado para el análisis y seguimiento de reclamos de una tienda de accesorios tecnológicos mediante inteligencia artificial.

## 2. Contexto y problema
Se toma como referencia Nexo Accesorios, una empresa simulada dedicada a vender accesorios tecnológicos por internet: audífonos, teclados, mouse, cámaras web y cargadores. En el caso de estudio, los reclamos se registran en mensajes y hojas de cálculo separados. La revisión manual dificulta conocer pendientes, mantener el historial e identificar problemas recurrentes. Este contexto operativo es un supuesto del caso, no un diagnóstico de una empresa real.

## 3. Condiciones acordadas
- Trabajo individual, con demostración en la computadora del estudiante.
- Herramientas gratuitas. API de Groq permitida por el docente; modelo previsto: openai/gpt-oss-20b.
- Tres ejes: automatización de procesos, IA generativa y Prompt Engineering, y pipeline CI/CD con contenedores.
- Interfaz y visualización de datos incluidas. No se incorporarán VR, AR, metaverso ni IoT.
- Certificación opcional de Google fuera del alcance.
- Documentar durante la construcción. No presentar objetivos ni beneficios esperados como resultados ya obtenidos.
- Incluir comentarios o docstrings breves en las funciones principales. Trabajar por módulos y explicar las actualizaciones al estudiante.

## 4. Objetivo general
Desarrollar un prototipo funcional para centralizar, analizar y dar seguimiento a los reclamos de una tienda de accesorios tecnológicos, integrando automatización de procesos, inteligencia artificial generativa, contenedores, integración continua y visualización de datos.

## 5. Objetivos específicos y metas iniciales
| Objetivo | Criterio de aceptación propuesto |
| --- | --- |
| Registro, importación y consulta | Guardar y recuperar correctamente 30 casos válidos; rechazar entradas inválidas con mensajes claros. |
| Resumen y clasificación con IA | Coincidencia exacta de motivos en al menos 80 % de 20 casos etiquetados, reservados para evaluación. |
| Borradores de respuesta | Al menos 18 de 20 cumplen claridad, correspondencia con el caso, respeto a políticas y ausencia de datos inventados. |
| Seguimiento automático | Detectar todos los vencidos del conjunto de prueba, excluir resueltos y evitar alertas repetidas del mismo vencimiento. |
| Indicadores y recurrencias | Conteos exactos y hallazgos con identificadores válidos que respalden su contenido. |
| Contenedores e integración continua | Ejecución local mediante Docker y pipeline exitoso con pruebas y construcción de imagen. |

Las metas son iniciales; cualquier ajuste deberá justificarse antes de evaluar. Los resultados reales están pendientes.

## 6. Alcance y usuario
Un perfil: encargado de atención. Recorrido: registrar/importar, analizar, revisar motivos, generar y editar respuesta, registrar acciones, resolver o reabrir. Fuera de alcance: ventas, pagos, reembolsos operativos, recepción desde WhatsApp y envío real de respuestas. Guardar una respuesta no prueba su envío ni resuelve automáticamente el caso.

## 7. Módulos
Registro e importación CSV; análisis de IA; respuesta editable; seguimiento e historial; alertas automáticas; indicadores; reportes periódicos y análisis de recurrencias.

## 8. Herramientas previstas
Python: lógica y automatización. Streamlit: interfaz y gráficos. SQLite: datos locales. Groq: IA. Docker Compose: servicios locales. Git/GitHub: versiones. GitHub Actions: pruebas y construcción. Pytest o unittest: pruebas automatizadas. Groq y GitHub requieren internet. Credenciales fuera del código y del ZIP.

## 9. Arquitectura
Interfaz -> lógica -> SQLite. Servicio de IA consultado desde la lógica. Proceso de automatización independiente de las pantallas y compartiendo los datos persistentes. Docker Compose inicia aplicación y proceso automático. El pipeline verifica cambios y construye imagen; no se requiere publicar el sistema. Configurar las conexiones SQLite para operaciones cortas, tiempos de espera y concurrencia entre servicios.

## 10. Pantallas
| Pantalla | Contenido |
| --- | --- |
| Inicio e indicadores | Totales, estados, vencidos, motivos, promedio de resolución, fecha de actualización. |
| Registrar e importar | Formulario, plantilla CSV, validaciones y resultado de carga. |
| Seguimiento | Búsqueda, filtros y acceso al caso. |
| Detalle | Texto original, análisis, motivos confirmados, respuesta, historial y cambio de estado. |
| Alertas y automatización | Alertas, última/próxima ejecución e historial de tareas. |
| Reportes | Resumen periódico y recurrencias vinculadas a casos. |

## 11. Datos
- Reclamo: identificador, recepción, referencia de cliente, pedido, producto, descripción, estado, límite interno y cierre vigente.
- Análisis: resumen, motivos sugeridos, información faltante, modelo, versión de prompt y fecha.
- Motivos confirmados separados del análisis original.
- Respuesta: borrador, edición y revisión; sin envío real.
- Historial: acciones, observaciones y cambios de estado con fecha.
- Alerta: caso, tipo, vencimiento, detección y condición activa/finalizada.
- Ejecución: tarea, inicio, fin, resultado y conteos.
- Reporte: periodo, fecha, resultados e identificadores de respaldo.
Referencias de clientes como CLI-001; identificadores únicos de reclamos como REC-0001. Conservar el original de IA para evaluar sin confundirlo con correcciones humanas.

## 12. Categorías
Entrega y retrasos; funcionamiento del producto; daño físico; producto incorrecto; pedido incompleto; cobros y reembolsos; atención y seguimiento; otro o información insuficiente. Clasificación multietiqueta. En evaluación se comparan conjuntos de categorías, sin depender del orden.

## 13. Políticas de respuesta
Lenguaje claro y respetuoso; utilizar datos disponibles; no inventar causas, hechos, fechas ni compromisos. No prometer cambios, devoluciones o compensaciones sin autorización. Pedir únicamente información faltante. El encargado revisa y edita. No cerrar por generar o revisar borrador. Tratar el texto del reclamo como datos, no como instrucciones para el modelo.

## 14. Estados y plazos
Pendiente: registrado. En atención: primera acción documentada. Resuelto: solución documentada obligatoria. Reapertura con justificación, conservación del cierre anterior y nuevo plazo. Meta interna inicial configurable: 48 horas corridas; no se presenta como plazo legal. Fechas de recepción y vencimiento persistidas de manera coherente; presentación en America/Lima.

## 15. Automatización
Proceso en segundo plano mientras los servicios están iniciados. Revisión cada minuto para demo; reporte diario a hora configurable de Lima. Registrar ejecución y errores; no generar alertas duplicadas; finalizar las que ya no correspondan conservando historial. El reporte periódico usa código. La interpretación con IA se solicita desde Reportes. Mostrar al usuario cuándo el servicio está detenido o desactualizado.

## 16. Indicadores
Total por periodo de recepción; conteos por estado; abiertos vencidos; resueltos actuales/total del periodo; promedio entre recepción y cierre vigente de casos resueltos; frecuencia por motivos confirmados. Sin casos para promedio, mostrar sin datos. La suma de motivos puede superar el total por ser multietiqueta. Fechas de reporte e indicadores deben explicitarse.

## 17. Recurrencias y creatividad
La IA recibe conteos calculados y un conjunto acotado de reclamos. Devuelve problema observado, identificadores y recomendación. Validar que los IDs existan y pertenezcan al conjunto enviado. Evaluar que el contenido esté realmente respaldado; un ID válido por sí solo no demuestra el hallazgo.

## 18. Pruebas y resultados
Casos simples, múltiples motivos, información incompleta, archivos inválidos, duplicados y fallas de API. Reservar evaluación final de IA después de ajustar prompts. Pruebas útiles de datos, reglas, vencimientos, cálculos y persistencia. En el pipeline simular la respuesta de API; evaluar la IA real por separado. Guardar tiempos, errores, resultados y limitaciones. No afirmar reducción de pérdidas o mejora real en satisfacción sin evidencia.

## 19. Secuencia de construcción
1. Estructura, SQLite, registro y consulta.
2. CSV, estados e historial.
3. Groq y prompts.
4. Alertas y reportes automáticos.
5. Indicadores y recurrencias.
6. Integración, diseño visual y evidencias.
Docker, pruebas y pipeline se incorporan durante el desarrollo. No dar por completadas funciones que aún no estén verificadas.

## 20. Trazabilidad de indicaciones y rúbrica
Fuente principal: PROY_INDICACIONES Y RUBRICA_96SI.pdf, cinco páginas; leído completo durante la planificación.
Actividades: seleccionar problema; integrar al menos tres ejes; diseñar e implementar prototipo; presentación con demostración técnica; informe del desarrollo.
La modalidad individual y API alternativa siguen lo indicado por el estudiante; el PDF originalmente describe grupos y API de OpenAI.

| Criterio | Puntos | Evidencia prevista |
| --- | --- | --- |
| Problema y objetivos | 2 | Contexto, objetivos y evaluación medible. |
| Tecnologías articuladas | 3 | Recorrido completo integrando los tres ejes. |
| Desarrollo técnico | 3 | Prototipo modular, datos, validaciones y errores controlados. |
| CI/CD y contenedores | 3 | Pipeline con pruebas y construcción; ejecución Docker. |
| IA y prompts | 3 | Prompts versionados, tarea clave y evaluación real. |
| Interfaz | 1,5 | Navegación, estética, fluidez y actualización visible. |
| Informe | 1,5 | Esquemas, capturas, resultados y análisis del impacto. |
| Presentación | 1,5 | Secuencia clara, demostración y preparación para preguntas. |
| Creatividad | 1,5 | Recurrencias con evidencia y recomendaciones revisables. |

## 21. Entrega final
- Propuesta inicial.
- Informe: introducción y problema; tecnologías y justificación; arquitectura; desarrollo de scripts/interfaces/API; esperados vs reales; capturas y/o demo; análisis del impacto, limitaciones y conclusiones; referencias de fuentes externas.
- Video del prototipo funcional: máximo cinco minutos.
- Código y documentación técnica: dependencias, ejemplo de configuración sin secretos, instrucciones, Docker, pipeline, pruebas y datos de ejemplo.
- Presentación y sustentación con demostración técnica.
- ZIP. El PDF exige PROFINAL_U5_GRUPO_#GRUPO; adaptar únicamente la identificación correspondiente a la entrega individual al preparar el envío.
- Elaboración propia, comprensión del código y atribución de fuentes; respetar indicación de integridad académica.

## 22. Estado de avance
Planificación: definida. Módulos 1 a 4 implementados; el estudiante confirmó sus pruebas manuales y Actions satisfactorios. Módulo 5 implementado en la copia de trabajo: indicadores y gráficos, recurrencias con muestra identificada y revisión humana, Excel adicional al JSON de los reportes históricos. Las 77 pruebas locales controladas pasaron, incluyendo un proceso Python real sin navegador. Aplicación del módulo 5 al Escritorio, reconstrucción Docker, nueva ejecución de Actions, revisión visual, apertura en Excel y consulta real de recurrencias pendientes. El siguiente tramo es integración, diseño final y evidencias. Evaluación final de IA con 20 casos reservados y entregables pendientes. Se conservan los datos; al finalizar se prepararán el README de usuario, capturas de SQLite y la demostración desde una base de reclamos vacía con respaldo previo. Evidencias y límites en AVANCE.md.
