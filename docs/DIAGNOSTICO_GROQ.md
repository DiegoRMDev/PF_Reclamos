# Diagnóstico del rechazo de Groq

## Comparación de versiones

Antes de esta actualización, el cliente HTTP y el servicio de IA del Escritorio coincidían con el paquete Ajuste1 que ya se había probado. Las actualizaciones Cierre y Pestañas no cambiaron los parámetros de la solicitud ni el prompt analisis-v2. Sí cambiaron presentación y prompt de respuesta.

El mensaje «Groq no pudo procesar la solicitud» no identificaba la causa: se usaba para múltiples HTTP, excluyendo los casos tratados por separado (401, 403 y 429). Ese texto no permite concluir si falló el formato de salida, un parámetro, el modelo o el servidor. Cambiar la clave no descarta un problema de formato o generación.

## Corrección comprobada

El cliente ahora muestra el estado HTTP y códigos/parámetros reconocidos, con explicaciones estáticas. Nunca muestra mensajes libres del proveedor, claves ni generación fallida. Mantiene el payload original, las validaciones y una sola solicitud por pulsación.

Si el intento falla, se identifica expresamente que lo mostrado es el análisis previo conservado. Se muestra su versión y no se permite generar una nueva respuesta con un análisis de versión antigua.

43 pruebas automatizadas pasaron: rechazo por formato, esquema, modelo, credenciales, permisos, límite y servidor; cuerpos de error no JSON o malformados; protección de credenciales; conservación de análisis, revisión, respuesta e historial; selección de pestaña tras el rechazo.

## Aplicar sin descarga

```powershell
cd "C:\Users\USER\Desktop\Proyecto_Reclamos_Tramo1\proyecto_reclamos"
Expand-Archive -LiteralPath "C:\Users\USER\Documents\Codex\2026-12-04\new-chat-4\outputs\Nexo_Accesorios_Modulo3_Diagnostico.zip" -DestinationPath . -Force
docker compose up --build -d
```

Actualizar localhost y pulsar Analizar reclamo con IA una vez en REC-0003. Compartir el nuevo mensaje que incluye HTTP y, cuando exista un código reconocido, su código. No compartir .env ni claves. La causa del rechazo real sigue pendiente de ese dato; este paquete corrige el diagnóstico y la presentación del resultado conservado.

## Documentación consultada

- https://console.groq.com/docs/errors
- https://console.groq.com/docs/structured-outputs

La documentación confirma soporte de JSON Schema estricto para los modelos configurados. No se cambia ese modo sin conocer el rechazo real. Las pruebas locales no consultaron la API real.
