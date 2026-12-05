# Nexo Accesorios — módulos 1 y 2

La guía acordada está en [docs/BORRADOR_PROYECTO.md](docs/BORRADOR_PROYECTO.md). Leerla antes de ampliar el sistema.

## Estado
Esta versión implementa registro, validaciones, SQLite, búsqueda, importación CSV, estados, reapertura, historial y filtros. Las funciones principales incluyen comentarios o docstrings breves. IA, automatización, indicadores y reportes se incorporarán en los siguientes tramos. Consultar docs/AVANCE.md para verificaciones realizadas.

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

## Pruebas de lógica
```powershell
python -m unittest discover -s tests -v
```
Las pruebas de lógica no requieren Streamlit. Con requirements.txt instalado se ejecutan también tres recorridos de interfaz con AppTest. Total de esta versión: 20 pruebas. Incluyen migración del módulo 1, persistencia, validaciones, importación y duplicados, rechazo de archivos incorrectos, filtros, resolución, reapertura y reversión de transacciones ante fallos. Sin Streamlit se omiten explícitamente los tres recorridos de interfaz. No sustituyen la comprobación visual.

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
Al subir el contenido de esta carpeta como raíz del repositorio DiegoRMDev/PF_Reclamos, el workflow ejecutará pruebas, construirá la imagen y comprobará el arranque del servidor. El estudiante confirmó que la versión inicial pasó el pipeline; esta actualización debe volver a verificarse al hacer push. No se ha subido código desde la preparación de este tramo.

## Recorrido manual del módulo
1. Intentar guardar con campos vacíos: debe mostrar validación.
2. Registrar CLI-001, PED-001, Teclado, y una descripción de al menos 10 caracteres.
3. Consultar el código generado y comprobar descripción y fechas en Lima.
4. Buscar por código o pedido.
5. Reiniciar la aplicación y comprobar que el registro continúa disponible.
