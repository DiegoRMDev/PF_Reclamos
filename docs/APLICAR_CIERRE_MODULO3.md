# Aplicar el cierre del módulo 3

Desde PowerShell:

```powershell
cd "C:\Users\USER\Desktop\Proyecto_Reclamos_Tramo1\proyecto_reclamos"
Expand-Archive -LiteralPath "C:\Users\USER\Documents\Codex\2026-12-04\new-chat-4\outputs\Nexo_Accesorios_Modulo3_Cierre.zip" -DestinationPath . -Force
docker compose up --build -d
```

Actualizar localhost:8501 y abrir Consultar reclamos. Seleccionar REC-0002.

1. Datos del reclamo: comprobar descripción, pedido, producto y fechas.
2. Asistencia con IA: generar otra respuesta con los motivos ya confirmados. No es necesario repetir un análisis analisis-v2 vigente. Verificar que no prometa cambios, entregas ni reembolsos sin autorización y que no dé por comprobado el error. Revisar, editar si corresponde y guardar. Consultar el original.
3. Seguimiento e historial: comprobar las acciones existentes. Registrar una observación o cambio solo si corresponde al caso; generar o revisar una respuesta no debe cambiar su estado.

Los borradores anteriores se conservan. La nueva versión solo se aplica al generar otra respuesta. El paquete contiene archivos de código, pruebas y documentación; no incluye base de datos, credenciales ni configuración de Docker.

Verificación local: 38 pruebas automatizadas satisfactorias con respuestas controladas. Pendientes: inspección visual del estudiante, nueva salida real de Groq y pipeline de esta actualización. La evaluación de IA con 20 casos reservados se realiza después de fijar los prompts y no debe incluir REC-0002, utilizado durante el desarrollo.
