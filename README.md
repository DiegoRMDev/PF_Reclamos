# Atención de reclamos — módulo inicial

La guía acordada está en [docs/BORRADOR_PROYECTO.md](docs/BORRADOR_PROYECTO.md). Leerla antes de ampliar el sistema.

## Estado
Esta entrega implementa registro, validaciones, SQLite, consulta y búsqueda. No incluye todavía importación CSV, cambios de estado, historial, IA, automatización ni reportes. No representa el proyecto final completo. Consultar docs/AVANCE.md para verificaciones realizadas.

## Ejecutar con Python
Requiere Python 3.12 o superior disponible en terminal. Desde esta carpeta, en PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Si Windows reconoce `py` en lugar de `python`, usar `py -3.12 -m venv .venv` en el primer paso.
Abrir http://localhost:8501. Los datos se guardan en data/reclamos.db.

## Pruebas de lógica
```powershell
python -m unittest discover -s tests -v
```
Las cinco pruebas de lógica no requieren Streamlit. Incluyen persistencia, validación, 30 registros, búsqueda y fecha límite. Con las dependencias instaladas también se ejecuta un recorrido de interfaz con AppTest; sin ellas, se omite explícitamente. No sustituyen la comprobación visual.

## Docker
Con Docker Desktop iniciado, desde esta carpeta:
```powershell
docker compose up --build -d
```
Abrir http://localhost:8501. Para detener sin borrar datos:
```powershell
docker compose down
```
Docker usa un volumen propio, distinto del archivo de datos de la ejecución con Python. No usar la opción de borrar volúmenes si se desean conservar los registros.

## Integración continua
Al subir el contenido de esta carpeta como raíz de un repositorio de GitHub, el workflow ejecutará pruebas, construirá la imagen y comprobará el arranque del servidor. El workflow está preparado, pero su ejecución remota debe verificarse en el repositorio. No se ha publicado ni creado ningún repositorio desde esta entrega.

## Recorrido manual del módulo
1. Intentar guardar con campos vacíos: debe mostrar validación.
2. Registrar CLI-001, PED-001, Teclado, y una descripción de al menos 10 caracteres.
3. Consultar el código generado y comprobar descripción y fechas en Lima.
4. Buscar por código o pedido.
5. Reiniciar la aplicación y comprobar que el registro continúa disponible.
