# Ajuste del borrador de respuesta v3

Este paquete contiene solo reclamos/prompts.py y documentación. Extraer su contenido en la raíz del proyecto existente, donde están app.py y compose.yaml, reemplazando los archivos correspondientes.

Desde PowerShell, en esa misma carpeta:

```powershell
docker compose up --build -d
```

Luego actualizar localhost:8501. Abrir REC-0002 y generar una nueva respuesta sugerida. Si el análisis actual es analisis-v2 y sus motivos están confirmados, no hace falta repetir el análisis. Si la aplicación solicita actualizar un análisis antiguo, analizar y confirmar primero.

Revisar la nueva respuesta: debe pedir únicamente información faltante y proponer revisar lo ocurrido e informar sobre opciones disponibles, sin ofrecer entregar, cambiar o reembolsar el producto sin autorización documentada. El borrador guardado anteriormente no se reescribe; la mejora se aplica a las nuevas generaciones.

Versiones: analisis-v2 (sin cambios), respuesta-v3 y politicas-v3.

Verificación local: 38 pruebas automatizadas satisfactorias con respuestas controladas. Prueba real con Groq de v3 pendiente; el prompt no garantiza por sí solo el cumplimiento en todas las generaciones.

Navegación propuesta, aún no implementada: mantener búsqueda y selección arriba y dividir el detalle en Datos del reclamo, Asistencia con IA y Seguimiento e historial.
