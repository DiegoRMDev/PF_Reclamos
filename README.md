# Nexo Accesorios

Aplicación local para registrar, analizar y dar seguimiento a los reclamos de una tienda de accesorios tecnológicos. Está dirigida al encargado de atención. El caso de negocio es simulado y busca centralizar información que se recibía mediante mensajes y hojas separadas.

## Funcionalidades

- Registro individual e importación CSV con validación y control de duplicados.
- Búsqueda y filtros por estado y fecha de recepción.
- Resumen, motivos y borrador de respuesta con IA, sujetos a revisión humana.
- Inicio de atención, observaciones, resolución y reapertura con historial.
- Alertas de vencimiento y reportes diarios mediante un proceso automático.
- Indicadores, gráficos y análisis de problemas recurrentes entre reclamos.
- Descargas de reportes en JSON y Excel; copia opcional de SQLite para consulta.

El encargado decide las acciones de atención. La aplicación no envía respuestas ni ejecuta cambios, devoluciones o reembolsos. Guardar un borrador no modifica el estado del reclamo.

## Tecnologías y enfoque

| Tecnología | Uso |
| --- | --- |
| Python y Streamlit | Reglas, formularios, navegación y gráficos. |
| SQLite | Persistencia de reclamos, gestiones, resultados de IA y revisiones. |
| Groq y Prompt Engineering | Resúmenes, clasificación, borradores y recurrencias. |
| Docker Compose | Ejecución de la interfaz y del proceso automático con almacenamiento compartido. |
| GitHub Actions | Pruebas automatizadas, construcción de la imagen y comprobación de ambos servicios. |

Se integran tres temas del proyecto: **automatización de procesos**, **IA generativa con Prompt Engineering** y **CI/CD con contenedores**. Los prompts delimitan las tareas y las salidas esperadas; las revisiones humanas permiten corregir las sugerencias. Las pruebas y el pipeline comprueban las reglas y la ejecución del sistema. La demostración se realiza localmente, sin un despliegue público automático.

## Requisitos

Docker Desktop con Compose iniciado, PowerShell, navegador y conexión a internet para la instalación y las consultas de IA. La ejecución de este proyecto se realiza con Docker; Python y sus dependencias se instalan dentro de los contenedores.

La IA necesita una clave válida de Groq y disponibilidad de su servicio. Las demás funciones pueden utilizarse sin clave de IA.

## Ejecución con Docker

Abrir PowerShell en la carpeta que contiene compose.yaml. Crear la configuración local si aún no existe:

```powershell
if (-not (Test-Path -LiteralPath ".env")) { Copy-Item -LiteralPath ".env.example" -Destination ".env" }
```

Editar .env y completar GROQ_API_KEY. GROQ_MODEL permite seleccionar el modelo; el configurado de referencia es openai/gpt-oss-20b. Conservar los demás valores de .env.example salvo que se necesite otra configuración. La clave real no debe compartirse ni subirse a Git.

```powershell
docker compose up --build -d
docker compose ps
```

Abrir http://localhost:8501. El diseño está preparado para el modo claro.

- **app:** interfaz y operaciones solicitadas por el encargado, incluidas las consultas a la IA.
- **worker:** revisión de vencimientos y generación del reporte diario. No utiliza la clave ni consulta a la IA.

Ambos servicios deben estar iniciados para utilizar todas las funciones. Para detenerlos conservando los datos y volver a iniciarlos:

```powershell
docker compose stop
docker compose up -d
```

SQLite se guarda en el volumen reclamos_data, en /app/data/reclamos.db dentro del contenedor. Los datos permanecen al recrear los servicios. Mantener el nombre de carpeta/proyecto Compose al actualizar permite reutilizar el mismo volumen. No eliminar el volumen si se necesitan conservar los registros.

La distribución no incluye una base de trabajo ni carga ejemplos automáticamente. En una instalación nueva se crean las tablas sin reclamos; también se crean registros internos de configuración, servicio y las tareas que correspondan. Actualizar una instalación existente conserva sus datos.

## Uso de la aplicación

1. **Registrar reclamo:** completar cliente, pedido, producto y relato. Se asignan un código y un límite interno.
2. **Importar CSV:** usar la plantilla única, revisar la vista previa y confirmar la carga. Los identificadores de origen ya registrados se omiten sin sobrescribir sus reclamos.
3. **Consultar reclamos:** buscar un caso y revisar sus datos. En Asistencia con IA, analizar, corregir y confirmar los motivos antes de generar una respuesta; revisar el texto antes de guardarlo.
4. **Seguimiento e historial:** documentar la primera gestión para iniciar la atención. Registrar observaciones y la solución al resolver. Una reapertura requiere una explicación, conserva el historial y asigna un nuevo plazo.
5. **Alertas y automatización:** consultar las alertas, el estado del servicio, su configuración y las ejecuciones. Pulsar Actualizar panel para consultar los cambios recientes. Las alertas finalizadas se conservan y pueden incluirse en la vista.
6. **Inicio e indicadores:** filtrar por recepción y consultar estados, productos, motivos confirmados y tiempos de resolución.
7. **Reportes:** consultar las capturas diarias o analizar recurrencias. Contrastar los reclamos citados antes de guardar la revisión de los hallazgos.

Las fechas se presentan en hora de Perú y se almacenan en UTC. El plazo inicial de 48 horas es una meta interna de atención, no un plazo legal. Cambiarlo afecta a nuevos reclamos y reaperturas, sin modificar los límites ya asignados.

### Automatización y reportes

La revisión inicial de vencimientos se realiza al iniciar worker y luego según el intervalo configurado, inicialmente 60 segundos. El reporte se programa a las 09:00 y reúne los reclamos recibidos el día anterior, sus estados al generarse y los vencidos abiertos de todas las fechas.

Si worker estaba detenido y se inicia después de la hora programada, genera el reporte de ayer si todavía no existe. No reconstruye todos los días omitidos. Cada día de recepción tiene una sola captura: si ya existe, no se duplica ni recalcula al solicitarla nuevamente. También se puede generar el reporte de ayer manualmente.

Los indicadores muestran la situación actual; el reporte conserva la situación al generarse. Por eso pueden presentar conteos distintos después de una resolución o reapertura. JSON y Excel contienen la misma captura guardada; Excel facilita su lectura en hojas de cálculo.

### IA y revisión humana

Las sugerencias no garantizan exactitud. Comprobar que aprovechen la información disponible y no prometan operaciones sin autorización. La guía por motivos y el aviso de posible riesgo ayudan a revisar; no certifican el contenido del borrador. Se conservan el resultado original y los datos de la revisión humana.

Las recurrencias comparan descripciones de varios reclamos aunque no tengan análisis individuales. Se utilizan hasta 24 casos recientes por orden de registro, con textos limitados a 700 caracteres y conteos del periodo. La pantalla permite comprobar la muestra y los casos citados. Los motivos de los indicadores proceden de la última confirmación del encargado.

La IA se consulta solamente al pulsar los botones correspondientes. Los textos libres se envían al proveedor y pueden contener información introducida por el operador; evitar datos personales o financieros innecesarios. Las referencias estructuradas de cliente y pedido no se incluyen automáticamente en el contenido del análisis.

## Plantilla CSV

Usar examples/plantilla_reclamos.csv o descargarla desde Importar CSV; ambas opciones corresponden al mismo archivo. Incluye filas ilustrativas que pueden sustituirse por los datos propios. Mantener los encabezados:

| Columna | Contenido |
| --- | --- |
| origen_id | Identificador único del reclamo en el archivo. |
| referencia_cliente | Referencia del cliente. |
| pedido | Número de pedido. |
| producto | Audífonos, Teclado, Mouse, Cámara web, Cargador u Otro accesorio. |
| descripcion | Relato de entre 10 y 5000 caracteres. |
| recibido_en | Fecha con zona horaria; vacía utiliza el momento de importación. |

Ejemplo de fecha: 2026-12-01T10:00:00-05:00. No usar fechas futuras. La plantilla deja la fecha vacía para poder utilizarla sin depender de una fecha fija. Se acepta UTF-8 con coma o punto y coma, hasta 500 filas y 1 MB. Los reclamos importados ingresan como Pendiente.

## Consultar SQLite desde el editor

Esta consulta es opcional; la aplicación permite revisar los reclamos sin abrir la base.

Con app iniciada, ejecutar en PowerShell desde el proyecto:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\scripts\Exportar_SQLite.ps1"
```

El comando crea una copia nueva en consultas_sqlite y muestra su ruta. Abrir el archivo .db indicado con la extensión SQLite del editor o con un visor compatible. Permite consultar tablas como reclamos, historial, analisis_ia, respuestas_ia, revisiones_motivos, alertas y reportes.

Es una copia del momento de exportación: no se actualiza automáticamente y editarla no modifica la aplicación. Ejecutar el comando otra vez para obtener datos recientes. La exportación utiliza el respaldo de SQLite y verifica integridad y SHA-256; evita perder cambios confirmados que aún se encuentren en archivos auxiliares. No copiar únicamente el archivo de la base de Docker mientras esté en uso.

Las copias exportadas quedan excluidas de Git y de la imagen Docker.

## Pruebas automatizadas y mantenimiento

Las pruebas usan bases temporales y respuestas de IA controladas, sin consumir Groq ni modificar los datos de trabajo. GitHub Actions ejecuta las pruebas, construye la imagen y comprueba app y worker al recibir un push o pull request. Conservar tests/ y .github/workflows/ci.yml.

Para aplicar cambios al código con Docker:

```powershell
docker compose up --build -d
```

## Problemas frecuentes

- **No abre la interfaz:** comprobar Docker Desktop, docker compose ps y el puerto 8501. Consultar docker compose logs app worker.
- **La automatización no está activa:** iniciar worker con docker compose up -d worker y actualizar el panel.
- **Fallan las consultas de IA:** revisar la clave, el modelo y los límites del proveedor. Si se modificó .env, recrear los servicios con docker compose up -d --force-recreate. No mostrar la clave en capturas.
- **El reporte ya existe:** se conserva la captura original; no es un error de duplicación.
- **La copia SQLite no muestra cambios recientes:** exportar una nueva y abrir el archivo indicado por el último comando.

## Estructura

- app.py: entrada de la interfaz.
- reclamos/: reglas, almacenamiento, IA, automatización, exportaciones y copia de SQLite.
- examples/plantilla_reclamos.csv: plantilla única.
- scripts/Exportar_SQLite.ps1: consulta opcional de la base de Docker.
- tests/ y .github/workflows/: comprobaciones y pipeline.
- .streamlit/: configuración visual.
- Dockerfile, compose.yaml y requirements.txt: ejecución y dependencias.
- .env.example: configuración de ejemplo sin clave real.

