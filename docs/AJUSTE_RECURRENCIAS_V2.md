# Ajuste de recurrencias tras la prueba real

Guía temporal de desarrollo. Aplicar después del paquete del módulo 5.

## Hallazgo y cambio

El estudiante compartió una consulta real con seis casos y dos motivos confirmados no repetidos. La IA devolvió cero hallazgos basándose en esos motivos, aunque REC-0003 y REC-0006 describen problemas de sonido en audífonos. Es una coincidencia de síntoma que merece revisión; no demuestra una misma causa técnica. La salida también decía muestra recortada cuando la cobertura indicaba cero textos recortados.

recurrencias-v2 instruye comparar todas las descripciones, incluidas las que no tienen motivos confirmados. Las categorías son información complementaria. Pide coincidencias concretas sin agrupar indiscriminadamente productos defectuosos ni inferir modelo, lote, proveedor o causa. Solo admite mencionar recortes y exclusión de casos cuando los conteos de cobertura lo respalden. No fuerza una conclusión concreta para estos seis códigos ni agrega detección semántica por palabras clave: la calidad del resultado nuevo debe contrastarse en una consulta real.

Los resultados anteriores se conservan. Si el guardado usa instrucciones antiguas, aparece un aviso para volver a analizar. Los gráficos pasan a una fila por gráfico para evitar que etiquetas largas se corten en ventanas estrechas. No cambian los cálculos, la estructura del reporte ni los servicios.

## Aplicar

```powershell
cd "C:\Users\USER\Desktop\Proyecto_Reclamos_Tramo1\proyecto_reclamos"
Expand-Archive -LiteralPath "C:\Users\USER\Documents\Codex\2026-12-04\new-chat-4\outputs\Nexo_Accesorios_Modulo5_AjusteRecurrencias.zip" -DestinationPath . -Force
docker compose up --build -d
```

Actualizar localhost:8501. Revisar los gráficos y abrir Reportes → Recurrencias con IA. Debe conservar el resultado anterior y mostrar el aviso. Pulsar Analizar recurrencias con IA y contrastar el nuevo resultado con los textos utilizados. No debe descartar casos solo por no estar clasificados ni decir que los textos están recortados si el contador es cero. No se garantiza que encuentre un patrón: esa conclusión depende del contenido y del modelo.

## Verificación efectuada

- Se abrió la aplicación real en localhost:8501. El panel mostró 6 casos, 1 abierto vencido, 1 resuelto, 16.7 % y 100.6 h.
- La tabla de consulta mostró cuatro pendientes, un caso en atención y uno resuelto, con dos casos por producto. Se revisaron los detalles de REC-0004: recepción 01/12/2026 10:00 y resolución vigente 05/12/2026 14:38; 100 h 38 min equivale a 100.633… h y se muestra como 100.6 h. REC-0005 permanecía pendiente con límite 03/12/2026 11:00.
- Se revisó el reporte histórico del 04/12/2026: generado 05/12/2026 12:04:11 de Lima, un recibido (REC-0001) y cero vencidos, coherente con el JSON y Excel compartidos.
- En la recurrencia guardada se observaron los seis textos, conteos 4/1/1, motivos 1/1, cobertura 6 de 6 y cero textos recortados. Se confirmó el problema de interpretación. No se pulsó Generar ni se cambió una revisión en la base del usuario.
- En la ventana estrecha de inspección se observó el corte de etiquetas en los gráficos de dos columnas. El ajuste usa todo el ancho disponible por gráfico; la presentación nueva debe comprobarse después de aplicar.
- La consulta directa a SQLite y reconstrucción Docker no se pudieron efectuar desde la terminal del asistente: la ejecución de docker.exe devolvió Acceso denegado. Se verificó la aplicación mediante su interfaz; no se afirma haber consultado la base activa por SQL ni haber desplegado el ajuste en el Escritorio.
- Suite completa: 78 pruebas locales con bases temporales y API controlada, incluyendo conservación de resultados antiguos y aviso de actualización sin llamadas automáticas. Evidencia: RESULTADO_PRUEBAS_RECURRENCIAS_V2.txt. No son una medición semántica de recurrencias-v2 con Groq real.

Los seis casos actuales son de desarrollo. La evaluación final reservada y el nuevo GitHub Actions siguen pendientes. No vaciar los datos; conservar las guías hasta consolidar el README final de usuario.
