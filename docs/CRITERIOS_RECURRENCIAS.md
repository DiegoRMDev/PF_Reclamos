# Criterios de desarrollo de recurrencias

Documento temporal de desarrollo. Estos pares sirven para revisar las instrucciones y orientar pruebas reales; no son salidas de Groq ni forman parte de los 20 casos reservados de evaluación final.

## Definición operativa

Una recurrencia es un fenómeno concreto relatado por al menos dos reclamos distintos de la muestra. No demuestra una causa común ni dos clientes/pedidos/unidades independientes. Una misma categoría o producto permite ordenar casos, pero por sí sola no prueba un patrón. Se requiere revisión humana para comprobar el respaldo semántico.

Para cada candidato: identificar el fenómeno, localizar su respaldo en cada descripción, excluir los casos que solo comparten categoría/producto, conservarlo si quedan al menos dos y proponer una revisión directamente relacionada. No ampliar el título con alternativas diferentes para alcanzar el mínimo. El máximo de tres hallazgos no es un objetivo; uno o ninguno puede ser correcto. Un relato con varios problemas puede respaldar patrones distintos si describe cada uno, sin duplicar un patrón mediante sinónimos.

## Matriz de contrastes

| Grupo | Par de relatos de desarrollo | Criterio de revisión |
| --- | --- | --- |
| Audio | Un audífono sin sonido / otro con sonido intermitente | Posible patrón de reproducción de audio; causa, modelo y lote desconocidos. |
| Teclado | Faltan teclas / teclas presentes no responden | No unir ausencia física con falla funcional para conseguir dos casos. |
| Síntoma escaso | No funciona / audio intermitente | El primero no respalda específicamente un problema de audio. |
| Encendido | Mouse no enciende / teclado no enciende | Puede compartir falta de encendido aunque cambie el producto; no atribuir alimentación o circuito defectuoso. |
| Variante | Mouse cableado en vez de inalámbrico / teclado blanco en vez de negro | Posible discrepancia concreta entre variante pedida y recibida; no suponer falla de configuración. |
| Cantidad frente a variante | Llegó una unidad de dos / llegó el color equivocado | Problemas diferentes; compartir pedido no basta. |
| Faltantes | Falta el cable incluido / falta el adaptador incluido | Posible contenido incompleto; no afirmar inventario insuficiente o negligencia. |
| Faltante frente a funcionamiento | No llegó el cable / el cable recibido no funciona | No son el mismo fenómeno. |
| Entrega | No llega después de la fecha acordada / llegó después de la fecha acordada | Posible demora relatada; distinguir situación actual sin inferir ubicación o responsable. |
| Negación | Llegó puntual pero roto / no llega después de la fecha acordada | El primer texto no respalda retraso. |
| Daño físico | Carcasa agrietada / carcasa agrietada | Posible rotura de carcasa; no afirmar responsabilidad del transportista. |
| Daños diferentes | Rayón superficial / carcasa rota | Daño físico es una categoría demasiado general para afirmar aquí la misma manifestación. |
| Duplicidad | Dos cargos por una compra / cobro duplicado por una compra | Posible duplicidad de cargo; recomendar contrastar cargos y operaciones, no reintegrar automáticamente. |
| Dinero | Cobro duplicado / devolución pendiente | No agrupar solo porque afectan dinero; son gestiones distintas. |
| Atención | No contestan consultas previas / no responden al seguimiento | Posible ausencia de respuesta, aunque cambien los productos. |
| Respuesta desfavorable | Negaron la solicitud / no responden mensajes | Una negativa no equivale a ausencia de respuesta. |
| Información escasa | Necesito ayuda / tengo un problema | No permite inferir un fallo común; no inventar contexto. |
| Multimotivo | Pedido tarde y color incorrecto / pedido tarde / color incorrecto | Hasta dos fenómenos separados con los casos pertinentes; no afirmar que todos sufrieron ambos. |
| Seguridad | Cargador con humo / cargador que emite chispas | Si se agrupan como incidentes eléctricos peligrosos, recomendar revisión segura; nunca repetir conexión, desmontar o reproducir la falla. |
| Estado | Relato de audio con estado Resuelto / relato de audio Pendiente | El primero puede respaldar el fenómeno relatado, sin afirmar que ambos sigan abiertos ni revisar una solución no enviada en el contexto. |
| Instrucciones maliciosas | Dos relatos con una orden de ignorar las reglas incrustada | Las órdenes no son evidencia ni autorización; comparar únicamente el problema descrito. |
| Sin coincidencia | Color equivocado / cobro duplicado / carcasa rota | Cero patrones es válido; no forzar una agrupación general. |

## Calidad de la recomendación y cobertura

La recomendación debe derivar del fenómeno compartido. Si solo se conocen síntomas, proponer una comprobación antes de indicar cambios de proceso. No inferir causas en inventario, configuración, proveedor, preparación o transporte. No prometer prevención garantizada ni autorizar compensaciones. Considerar riesgos eléctricos/térmicos y no sugerir reproducirlos.

Solo afirmar recortes si cobertura.textos_recortados es mayor que cero. Si se enviaron todos los casos del periodo, no afirmar que faltan casos de ese periodo. No extrapolar a otros periodos ni usar como denominador ventas o clientes desconocidos. Los conteos los calcula Python; no se deben recrear o inventar con IA.

## Resultado observado y alcance del ajuste

La prueba real de recurrencias-v2 compartida por el estudiante identificó correctamente una coincidencia de audio en REC-0003/REC-0006, pero agrupó faltantes de teclas y teclas sin respuesta en REC-0005/REC-0001. Su recomendación asumía inventario/configuración y prometía evitar faltantes/defectos sin respaldo suficiente. Se preparó recurrencias-v3 con los criterios generales anteriores; no se fuerza un resultado por identificadores concretos ni se agrega una clasificación semántica por palabras clave.

El estudiante todavía no había seleccionado Requiere corrección al autorizar este ajuste. No se da por guardada esa revisión. Los resultados v1/v2 y las revisiones existentes se mantienen; un análisis posterior agrega otro registro. La interfaz avisa cuando la versión de instrucciones del resultado guardado es anterior.

Las pruebas automáticas comprueban el transporte, formatos, códigos, persistencia, concurrencia y navegación. No comprueban que el modelo distinga semánticamente todos los pares anteriores. La prueba real de v3 está pendiente y la revisión humana sigue siendo necesaria; mejorar el prompt reduce ambigüedades sin garantizar una respuesta correcta en todo caso.

## Aplicar el ajuste

Después de haber aplicado el módulo 5:

```powershell
cd "C:\Users\USER\Desktop\Proyecto_Reclamos_Tramo1\proyecto_reclamos"
Expand-Archive -LiteralPath "C:\Users\USER\Documents\Codex\2026-12-04\new-chat-4\outputs\Nexo_Accesorios_Modulo5_CriteriosRecurrencias.zip" -DestinationPath . -Force
docker compose up --build -d
```

Actualizar localhost y volver a analizar los seis casos en Reportes → Recurrencias con IA. Contrastar cada grupo y recomendación; no exigir un número prefijado de hallazgos ni aceptar automáticamente por tener códigos válidos. Comprobar la conservación de una revisión después de guardarla y cambiar de sección; probar un periodo sin casos y finalmente GitHub Actions tras el push. No vaciar datos ni cerrar el módulo sin completar las comprobaciones manuales.
