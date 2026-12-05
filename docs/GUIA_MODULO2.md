# Actualización al módulo 2 — Nexo Accesorios

## 1. Carpeta de trabajo
Mantén la misma carpeta desde la que ejecutaste Docker y Git:
```powershell
cd "C:\Users\USER\Desktop\Proyecto_Reclamos_Tramo1\proyecto_reclamos"
```
El nombre de la carpeta sigue siendo correcto aunque ahora incorpore el módulo 2. No crees otro proyecto Compose: usa el mismo para que encuentre su volumen de datos.

## 2. Respaldo y parada
Con la versión anterior todavía en funcionamiento, crea una copia SQLite dentro del volumen:
```powershell
docker compose exec -T app python -c "import sqlite3; src = sqlite3.connect('/app/data/reclamos.db'); dst = sqlite3.connect('/app/data/respaldo_modulo1.db'); src.backup(dst); dst.close(); src.close(); print('Respaldo creado')"
```
Este respaldo conserva el estado antes de la migración. Si el comando falla, detente y comparte el error. Después:
```powershell
docker compose down
```
No agregues la opción `-v`, que elimina los volúmenes.

## 3. Copiar la actualización
Extrae el ZIP del módulo 2 en una carpeta temporal. Copia su contenido (app.py, reclamos, tests, docs y los demás archivos) DENTRO de la carpeta de trabajo del paso 1, reemplazando archivos cuando Windows lo solicite. No borres la carpeta original ni su directorio .git. El ZIP contiene archivos en su raíz, sin otra carpeta proyecto_reclamos anidada. No incluye bases de datos, credenciales ni entornos virtuales.

## 4. Reconstruir y abrir
```powershell
docker compose up --build -d
```
```powershell
docker compose ps
```
Abre http://localhost:8501 y actualiza la página. Debe mostrar Nexo Accesorios y tres secciones: Registrar reclamo, Consultar reclamos e Importar CSV.
La base se amplía al abrir la aplicación; los reclamos anteriores conservan códigos y datos.
Si no arranca:
```powershell
docker compose logs --tail 80 app
```

## 5. Prueba de seguimiento
1. Consulta tu reclamo del módulo 1 y comprueba sus datos. Su historial indica cuándo comienza el seguimiento detallado.
2. Intenta iniciar atención sin observación: debe rechazarlo.
3. Inicia atención con una nota, por ejemplo: Se revisará el producto y el comprobante.
4. En Acción selecciona Resolver reclamo y documenta una solución de prueba.
5. Comprueba el estado Resuelto y su fecha de resolución.
6. Reabre explicando el motivo. Debe regresar a En atención, renovar el plazo interno y conservar el cierre anterior en el historial.
7. Prueba los filtros de estado y fecha.

## 6. Prueba de CSV
1. En Importar CSV descarga la plantilla (también está en examples/plantilla_reclamos.csv).
2. Cárgala sin modificar: debe mostrar vista previa, sin guardar aún.
3. Confirma: debe importar dos reclamos con códigos internos nuevos.
4. Confirma otra vez: debe importar cero y omitir dos por identificador repetido.
5. Consulta los casos y su entrada de importación en el historial.
6. Los ejemplos usan recibido_en vacío: se registra la hora de confirmación. Para editar la plantilla, conserva los encabezados, utiliza productos permitidos y guarda CSV UTF-8.

## 7. Persistencia
```powershell
docker compose down
docker compose up -d
```
Comprueba que registros, estados e historial se conservan.

## 8. Guardar en GitHub después de probar
```powershell
git status
git add .
git commit -m "Agregar importación CSV e historial de reclamos"
git push
```
Comprueba el resultado de Pruebas y contenedor en GitHub Actions. No se ejecutó ni se hizo push desde la preparación de esta entrega.

## Estado
Implementados: módulos 1 y 2. Pruebas locales: 20 satisfactorias. Próximo módulo: IA con Groq y prompts. Automatización, indicadores y reportes todavía pendientes.
