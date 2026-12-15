# Estado de implementación

Actualizado el 15 de diciembre de 2026. Linux con laboratorio, código f643d2d. La edición de escritorio sigue en desarrollo.

| Área | Comprobado | Trabajo pendiente |
| --- | --- | --- |
| Laboratorio | Cola SQLite, siete roles, tres generaciones secuenciales por ensayo, consulta por tema, pausa y revisión, incorporación explícita de cálculos, indicadores y registro diario. | Evaluación factual general, inferencia paralela, presupuestos estrictos por proceso y pruebas prolongadas. |
| Memoria conversacional | Guardado local reversible de recuerdos, notas y tareas sencillas. Plan semanal basado en la materia guardada y la agenda. | Interpretación de peticiones ambiguas y correcciones complejas. |
| Evolución experimental | Validación de datos y filtro de candidatos de destilación. | QLoRA, fusión y entrenamiento efectivo requieren una estación compatible. No se promovió ningún modelo. |
| Escritorio | Ventana Qt en Linux con inferencia real y biblioteca local. 69 pruebas locales. Doble clic en Thunar verificado en una carpeta aislada. | Validación de accesibilidad y flujos completos en otros sistemas. |
| Estudios | Fichas, cinco materias de práctica guiada, cuatro niveles, correcciones explicadas, progresión, repaso y agenda adaptativa. | Evaluación libre razonada en asignaturas arbitrarias y seguimiento longitudinal del método. |
| Organización | Comandos en español, fechas, prioridad, repetición diaria o semanal, vista por rango e ICS básico. | Notificaciones físicas en cada sistema, edición avanzada de proyectos, mes natural y recurrencias ICS completas. |
| Investigación | Una consulta real programada encontró seis extractos de tres dominios y programó la siguiente ejecución semanal. Pausa y cancelación locales descartan resultados. | Contraste de afirmaciones en páginas completas, control de caducidad, cuotas globales y más pruebas con fuentes hostiles. |
| Conversaciones | 161 turnos sintéticos, 25.685 tokens, recuperación correcta del primer código. Mensaje de más de 40.000 caracteres respondido. Paginación de 40 turnos. FTS5 y 167 resúmenes persistentes en el ensayo de 5.000 mensajes. | Medición en historiales de años y búsqueda vectorial exhaustiva. |
| Aprendizaje | Memoria explícita y recuperación de documentos, E5 multilingüe y panel de incorporaciones. | Contradicciones de significado complejo, actualización basada en caducidad y validación prolongada. La consolidación diaria disponible se limita a registros autorizados, extractos y claves simples. |
| Entrenamiento | Se validó el filtro de autorización, duplicados y separación de datos en entrenamiento/adaptar.py. | Exportación, carga y desactivación GGUF ensayadas con matrices neutras. No se ejecutó el entrenamiento. Requiere pesos Transformers separados y una estación CUDA BF16. |
| Voz | eSpeak NG produjo un WAV y Vosk reconoció el texto sintético en español. | El modo de cinco turnos, voces y volumen están integrados. Faltan entrada y salida físicas y pruebas conversacionales prolongadas. En Linux se requieren arecord y espeak-ng. |
| Privacidad | Migración SQLite, rechazo de contraseña errónea y de copia dañada, recuperación de respaldo, eliminación y apertura posterior. | Prueba prolongada de inactividad, cortes de corriente y bases grandes. El almacenamiento inicial está sin cifrar. |
| Plataformas | Linux x86-64 probado en escritorio. Las seis arquitecturas de la fase anterior terminaron de compilar en CI. Esta ampliación se ha empaquetado para Linux x86-64. | Dispositivos físicos, validación de la edición Core fuera de Linux x86-64, firma y notarización. |
| Auto Connect | Agente Qt de sesión. Revocación, detección y control de cambios con dispositivos simulados. | Identificación física fiable, instalación optativa y pruebas de montaje real. |
| Booteable | Sin cambios en discos físicos. | No hay imagen validada. Faltan herramientas live-build y QEMU en el entorno de trabajo y ensayos BIOS y UEFI. |
| Modelos | Qwen2.5 1.5B Q4_K_M. 194/200 coincidencias aritméticas y 26/35 generales con Qwen. La herramienta numérica resolvió después las 200 operaciones. Perfiles de ahorro y selección local GGUF por recursos. Panel CPU, memoria, batería y disco. | Comparación con Qwen2.5 3B documentada en BENCHMARKS.md. Falta detección fiable de VRAM. |
| Distribución | [Preliminar Linux x86-64](https://github.com/Dirix24/Daras-IA/releases/tag/linux-hibrido.1) con pesos, tokenizador, OCR y modelo de voz. | Paquete universal sin duplicación, USB real y Releases estables. |

## Chat híbrido

El globo controla los modos Automático, Offline e Investigación. La autorización se limita a temas públicos guardados. Las fuentes aceptadas se guardan por separado del historial y pueden actualizarse al superar siete días. Los resultados sin fecha suficiente no sirven como prueba de actualidad. La cobertura de temas y las fechas disponibles dependen del proveedor. La autorización no da acceso general a Internet al modelo.

## Cambios de Linux Core

El panel diario permite gestionar objetivos, listas y hábitos. El análisis de código es estático. La lectura de documentos incluye EPUB, imágenes y PDF escaneado. El OCR acertó los 14 ejemplos sintéticos. Ruta MTMD opcional sin pesos visuales para validar. Se comprobaron seis formatos de salida y la recuperación tras un fallo de escritura simulado. [Evidencia](TEST_REPORT.md).

Al exigir una letra mediante gramática, 156 de 196 respuestas fueron correctas y las 196 respetaron el formato. En el ensayo original solo una respuesta fue exacta. [Resultados y criterios](BENCHMARKS.md).

## Reproducción

- `python -m unittest discover -s tests -v` con las dependencias de escritorio.
- `python evaluacion/largo.py` para el historial largo y el mensaje extenso.
- `python evaluacion/medir.py resultados-locales.jsonl` para 200 entradas independientes sin historial. La batería mide solo operaciones numéricas, no exactitud general.
- [Compilación tras corregir el bloqueo de SQLite en Windows](https://github.com/Dirix24/Daras-IA/actions/runs/49362893496). [Reintento específico con MSVC ARM](https://github.com/Dirix24/Daras-IA/actions/runs/49362975391).

Los pesos viven fuera del historial Git. No hay publicación estable de estos cambios.

## Cambios de Linux Aula

La práctica se verificó con una sesión interactiva Qt, progresión, respuestas fraccionarias equivalentes y 400 ejercicios generados. Los 400 casos son controles de consistencia, no una evaluación pedagógica independiente. Se registran resultados de las pruebas por área en [evaluacion](evaluacion/README.md). La distribución completa universal y la imagen arrancable continúan pendientes.
