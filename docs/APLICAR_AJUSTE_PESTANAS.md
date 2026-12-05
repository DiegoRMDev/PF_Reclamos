# Corrección de pestañas del módulo 3

Desde PowerShell:

```powershell
cd "C:\Users\USER\Desktop\Proyecto_Reclamos_Tramo1\proyecto_reclamos"
Expand-Archive -LiteralPath "C:\Users\USER\Documents\Codex\2026-12-04\new-chat-4\outputs\Nexo_Accesorios_Modulo3_Pestanas.zip" -DestinationPath . -Force
docker compose up --build -d
```

Actualizar localhost:8501. Si el navegador conserva la página anterior, usar Ctrl+F5 una vez.

El detalle conserva la pestaña activa durante las recargas de botones y formularios. No se cambia la lógica de estados ni de IA. Los prompts conservan analisis-v2, respuesta-v4 y politicas-v3.

Verificación automatizada: 39 pruebas satisfactorias. Incluye las tres pestañas, análisis, confirmación de motivos, generación y guardado de respuestas, consulta del original, errores y seguimiento. Se verifica el estado y la selección enviada al navegador. No fue posible inspeccionar visualmente el parpadeo en esta sesión porque el acceso al navegador no estuvo disponible.

El paquete no contiene credenciales ni datos de reclamos, y no cambia compose.yaml ni el volumen de datos.
