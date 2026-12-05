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
- Docker no disponible en el entorno inspeccionado; imagen, Compose y pipeline todavía sin ejecutar. No se ha creado ni publicado un repositorio.
- Evidencia automatizada: docs/RESULTADO_PRUEBAS.txt. La comprobación visual manual y la captura de pantallas siguen pendientes.

## Decisiones
- La fecha se almacena en UTC y se presenta en Lima.
- El primer módulo fija 48 horas; se hará configurable con la automatización.
- Se permiten múltiples reclamos para un mismo pedido. La futura importación evitará duplicados por identificador del reclamo.
- No introducir datos o resultados de IA ficticios como si procedieran de la API.
