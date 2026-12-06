# Nexo Accesorios - módulos 1 a 5

La guía acordada está en [docs/BORRADOR_PROYECTO.md](docs/BORRADOR_PROYECTO.md). Leerla antes de ampliar el sistema.

## Estado
Esta versión implementa registro, SQLite, búsqueda, CSV, estados, historial, filtros y asistencia con Groq: análisis, confirmación de motivos, borrador y revisión. Incluye alertas, reportes diarios y un proceso automático independiente. Agrega indicadores y gráficos, recurrencias con revisión humana y Excel adicional al JSON del reporte histórico. Consultar docs/AVANCE.md para verificaciones; la evaluación final de precisión de IA sigue pendiente.

Para esta actualización, seguir [docs/GUIA_MODULO5.md](docs/GUIA_MODULO5.md). Las tareas automáticas se explican en [docs/GUIA_MODULO4.md](docs/GUIA_MODULO4.md) y la configuración inicial de IA en [docs/GUIA_MODULO3.md](docs/GUIA_MODULO3.md). Crear .env desde .env.example y colocar la clave solo en la computadora local. Compose lo monta como secreto de lectura; no queda en la imagen. Las pruebas y el pipeline no necesitan la clave.

Para actualizar la instalación del módulo 1, seguir [docs/GUIA_MODULO2.md](docs/GUIA_MODULO2.md). Mantener la carpeta Compose y el volumen existentes.

## Ejecutar con Python
Requiere Python 3.12 o superior disponible en terminal. Desde esta carpeta, en PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Si Windows reconoce `py` en lugar de `python`, usar `py -3.12 -m venv .venv` en el primer paso.
Abrir http://localhost:8501. Los datos se guardan en data/reclamos.db.
Para ejecutar las tareas automáticas sin Docker, abrir otra terminal en esta carpeta:
```powershell
.\.venv\Scripts\python.exe -m reclamos.worker
```
Mantener ambos procesos iniciados. El worker no necesita clave de IA.

## Pruebas de lógica

El ajuste actual de recurrencias se aplica según [docs/CRITERIOS_RECURRENCIAS.md](docs/CRITERIOS_RECURRENCIAS.md). La suite tiene 79 pruebas; el resultado original del módulo 5 conserva su evidencia de 77 pruebas. La documentación de los ajustes previos se mantiene como evidencia de desarrollo.
```powershell
python -m unittest discover -s tests -v
```
Instalar requirements.txt antes de ejecutar la suite completa. Las 79 pruebas incluyen los módulos anteriores, asistencia con respuestas controladas, fallos de API y revisión humana. Verifican el proceso automático real con base temporal y sin navegador, concurrencia, indicadores, límites de fechas en Lima, clasificación revisada, persistencia de recurrencias, navegación y XLSX basado en la captura histórica. No hacen consultas reales a Groq ni demuestran precisión semántica del modelo. No sustituyen la comprobación visual, la apertura en Excel ni la evaluación con casos reservados.

## Docker
Con Docker Desktop iniciado y .env creado desde .env.example, desde esta carpeta (el archivo debe existir incluso si la clave está vacía):
```powershell
docker compose up --build -d
```
Compose inicia app y worker compartiendo el volumen de SQLite. Abrir http://localhost:8501. Para detener sin borrar datos:
```powershell
docker compose down
```
Docker usa un volumen propio, distinto del archivo de datos de la ejecución con Python. No usar la opción de borrar volúmenes si se desean conservar los registros.

## Integración continua
Al subir el contenido de esta carpeta como raíz del repositorio DiegoRMDev/PF_Reclamos, el workflow ejecutará pruebas, construirá la imagen y comprobará el servidor y el worker con un volumen temporal compartido. El estudiante confirmó que los módulos 1 a 4 pasaron Actions; el módulo 5 debe verificarse al hacer push. No se ha subido código desde la preparación de este tramo.

## Recorrido manual del módulo
1. Intentar guardar con campos vacíos: debe mostrar validación.
2. Registrar CLI-001, PED-001, Teclado, y una descripción de al menos 10 caracteres.
3. Consultar el código generado y comprobar descripción y fechas en Lima.
4. Buscar por código o pedido.
5. Reiniciar la aplicación y comprobar que el registro continúa disponible.
