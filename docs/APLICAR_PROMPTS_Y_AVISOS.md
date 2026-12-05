# Prompts generales y avisos de acciones

```powershell
cd "C:\Users\USER\Desktop\Proyecto_Reclamos_Tramo1\proyecto_reclamos"
Expand-Archive -LiteralPath "C:\Users\USER\Documents\Codex\2026-12-04\new-chat-4\outputs\Nexo_Accesorios_Modulo3_Prompts_Avisos.zip" -DestinationPath . -Force
docker compose up --build -d
```

Actualizar localhost:8501. Las versiones nuevas son analisis-v3, respuesta-v5 y politicas-v4. Para usar un reclamo anterior, analizarlo otra vez, confirmar los motivos y generar una nueva respuesta. Los análisis, borradores y revisiones anteriores permanecen en la base; no se reescriben.

Cambios principales:
- Clasificación con criterios para todas las categorías, varios problemas, negaciones y datos insuficientes.
- Preguntas relevantes: sin fotos para demostrar audio/conexión ni fecha de compra por rutina. Considera hasta cinco gestiones recientes de hasta 500 caracteres cada una en análisis y respuesta.
- Respuestas breves, sin prometer soluciones ni inventar gestiones o condiciones comerciales.
- Toast de éxito de cinco segundos, emitido una vez por acción. Errores con toast de seis segundos y explicación junto al formulario. Progreso de IA con indicador y tiempo transcurrido.
- El estado de respuesta revisada se presenta como una leyenda discreta, no como una confirmación de éxito permanente.

Comprobar en localhost el análisis, motivos, respuesta, guardado revisado, consulta del original y seguimiento. Tras cada éxito debe aparecer un toast y no repetirse por navegar. Un error debe mantener el estado del caso y mostrar su explicación. Los avisos pueden permanecer mientras el cursor esté sobre ellos, conforme al comportamiento de Streamlit.

44 pruebas automatizadas controladas satisfactorias. No se inspeccionó visualmente el navegador ni se ejecutó Groq en esta sesión. Los 16 casos de CASOS_DESARROLLO_PROMPTS.md son de desarrollo, no evidencia de precisión. La evaluación final con otros 20 casos continúa pendiente. El paquete no modifica Docker Compose ni incluye bases, claves o entornos virtuales.
