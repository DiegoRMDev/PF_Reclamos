# Módulo 3 — asistencia con Groq

## 1. Aplicar la actualización
Desde PowerShell, utiliza la misma carpeta de trabajo:
```powershell
cd "C:\Users\USER\Desktop\Proyecto_Reclamos_Tramo1\proyecto_reclamos"
Expand-Archive -LiteralPath "C:\Users\USER\Documents\Codex\2026-12-04\new-chat-4\outputs\Nexo_Accesorios_Modulo3.zip" -DestinationPath . -Force
```
El paquete no incluye un .env real, bases de datos, entornos virtuales ni .git. Mantiene el nombre del proyecto Compose y su volumen. Se agregan tablas de IA sin borrar las anteriores.

## 2. Configurar la clave en tu computadora
```powershell
if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
notepad .env
```
Completa el archivo en el editor, no en el chat:
```dotenv
GROQ_API_KEY=TU_CLAVE_REAL_DE_GROQ
GROQ_MODEL=openai/gpt-oss-20b
```
Reemplaza el marcador por tu clave. Puedes crear o consultar tus claves en https://console.groq.com/keys . Guarda y cierra el editor. El nombre debe ser .env, sin .txt.

El archivo es texto local, no está cifrado. .gitignore lo excluye de Git y .dockerignore lo excluye de la imagen. Compose lo monta como secreto de solo lectura. La clave se usa en la cabecera de autenticación con Groq, no en los prompts ni en la base. No compartas el archivo ni capturas de su contenido. Solo .env.example, vacío, se entrega y se sube al repositorio.

## 3. Reconstruir e iniciar
```powershell
docker compose up --build -d
```
Abre http://localhost:8501 . Asistencia con IA aparece al abrir un reclamo en Consultar reclamos. Si cambias la clave después, recrea el contenedor con docker compose up -d --force-recreate.

Sin Docker: instala requirements.txt y ejecuta python -m streamlit run app.py. La aplicación busca .env en la raíz del proyecto. RECLAMOS_ENV_FILE solo se configura en Compose para señalar el secreto montado.

## 4. Prueba real
1. Abre un reclamo concreto, por ejemplo: El pedido llegó tarde y el teclado no responde al conectarlo.
2. Pulsa Analizar reclamo con IA y revisa resumen, motivos y datos faltantes. Abrir la página no consulta la API.
3. Comprueba si detecta entrega y funcionamiento. Corrige los motivos si corresponde y pulsa Confirmar motivos.
4. Genera una respuesta sugerida. Revisa que corresponda al caso y no prometa devoluciones ni fechas no autorizadas.
5. Edita, marca que revisaste el contenido y guarda la respuesta revisada.
6. Consulta el borrador original; permanece separado de tu edición.
7. El estado del caso debe conservarse. No se envían mensajes al cliente.
8. Reinicia el contenedor sin borrar el volumen y comprueba persistencia.

Las pruebas automatizadas utilizan respuestas controladas; no demuestran precisión real del modelo. La evaluación con 20 casos reservados queda pendiente.

## 5. Errores
- Clave rechazada: revisa la clave y los permisos en Groq.
- Límite de uso: espera antes de reintentar; no hay reintentos automáticos.
- Conexión, tiempo agotado o salida incompleta: el reclamo y resultados anteriores siguen guardados.
- Caso modificado durante la consulta: actualiza y revisa antes de reintentar.
- Compose no encuentra .env: comprueba ubicación y nombre.
Comparte solo el mensaje visible, sin clave ni contenido del archivo privado.

## 6. GitHub
```powershell
git check-ignore .env
git status --short
```
El primero debe mostrar .env. El segundo puede mostrar .env.example, pero no .env ni .env.txt. Después de probar:
```powershell
git add .
git commit -m "Integrar análisis y respuestas con Groq"
git push
```
El pipeline usa respuestas controladas: no requiere una clave real ni secretos de GitHub Actions. La imagen arranca sin clave; las funciones de IA solo se habilitan al configurarla.
